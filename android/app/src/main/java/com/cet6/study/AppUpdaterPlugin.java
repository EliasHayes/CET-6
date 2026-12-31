package com.cet6.study;

import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;

import androidx.core.content.FileProvider;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedInputStream;
import java.io.BufferedReader;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.Callable;
import java.util.concurrent.CompletionService;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorCompletionService;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicLongArray;
import java.util.concurrent.atomic.AtomicReference;

import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.Response;
import okhttp3.ResponseBody;

/**
 * 应用内更新：检查最新 Release 的 update.json，多下载源测速后多连接分块下载并校验 APK，
 * 断线或重启后可复用已完成分块 / 单连接下载的 .part 文件继续下载。
 */
@CapacitorPlugin(name = "AppUpdater")
public class AppUpdaterPlugin extends Plugin {
    private static final String DEFAULT_MANIFEST = "https://github.com/EliasHayes/CET-6/releases/latest/download/update.json";
    private static final String GH_LATEST_MANIFEST = "https://github.com/EliasHayes/CET-6/releases/latest/download/update.json";
    private static final String GH_RAW_MANIFEST = "https://raw.githubusercontent.com/EliasHayes/CET-6/main/update.json";
    /* 国内网络直连 GitHub 经常超时：主源 + 国内可达镜像并发竞速，全部失败再用 jsDelivr 兜底 */
    private static final String[] MANIFEST_PRIMARY = {
            GH_LATEST_MANIFEST,
            "https://gh-proxy.com/" + GH_LATEST_MANIFEST,
            "https://ghproxy.net/" + GH_LATEST_MANIFEST,
            "https://gh-proxy.com/" + GH_RAW_MANIFEST,
            GH_RAW_MANIFEST
    };
    private static final String[] MANIFEST_FALLBACK = {
            "https://cdn.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json",
            "https://fastly.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json",
            "https://gcore.jsdelivr.net/gh/EliasHayes/CET-6@main/update.json"
    };
    private static final String USER_AGENT = "CET6-Study-Updater";
    private static final int PROBE_BYTES = 64 * 1024;
    private static final long CHUNK_SIZE = 512 * 1024;
    private static final int DOWNLOAD_THREADS = 6;
    private static final int MAX_ATTEMPTS = 2;
    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final OkHttpClient manifestClient = new OkHttpClient.Builder()
            .followRedirects(true)
            .followSslRedirects(true)
            .connectTimeout(5, TimeUnit.SECONDS)
            .readTimeout(6, TimeUnit.SECONDS)
            .callTimeout(8, TimeUnit.SECONDS)
            .build();
    private final OkHttpClient probeClient = new OkHttpClient.Builder()
            .followRedirects(true)
            .followSslRedirects(true)
            .connectTimeout(15, TimeUnit.SECONDS)
            .readTimeout(15, TimeUnit.SECONDS)
            .callTimeout(20, TimeUnit.SECONDS)
            .build();
    private final OkHttpClient downloadClient = new OkHttpClient.Builder()
            .followRedirects(true)
            .followSslRedirects(true)
            .connectTimeout(25, TimeUnit.SECONDS)
            .readTimeout(120, TimeUnit.SECONDS)
            .writeTimeout(30, TimeUnit.SECONDS)
            .build();

    private volatile List<String> pendingUrls = Collections.emptyList();
    private volatile String pendingSha256 = null;
    private volatile String pendingName = null;
    private volatile long pendingSize = 0;
    private volatile File downloadedApkFile = null;

    private String currentVersion() {
        try {
            PackageInfo info = getContext().getPackageManager().getPackageInfo(getContext().getPackageName(), 0);
            return info.versionName == null ? "0" : info.versionName;
        } catch (Exception e) {
            return "0";
        }
    }

    private static int parseIntSafe(String s) {
        try {
            return Integer.parseInt(s.trim());
        } catch (Exception e) {
            return 0;
        }
    }

    private static int compareVersions(String a, String b) {
        String[] pa = String.valueOf(a).replaceFirst("^v", "").split("\\.");
        String[] pb = String.valueOf(b).replaceFirst("^v", "").split("\\.");
        int n = Math.max(pa.length, pb.length);
        for (int i = 0; i < n; i++) {
            int x = parseIntSafe(i < pa.length ? pa[i] : "0");
            int y = parseIntSafe(i < pb.length ? pb[i] : "0");
            if (x != y) return x > y ? 1 : -1;
        }
        return 0;
    }

    private static boolean allowedUrl(String url, boolean allowHttp) {
        if (url == null) return false;
        if (url.startsWith("https://")) return true;
        return allowHttp && url.startsWith("http://");
    }

    private static String message(Throwable e) {
        return e == null ? "未知错误" : (e.getMessage() == null ? e.toString() : e.getMessage());
    }

    private HttpURLConnection openConnection(String urlString, boolean forDownload) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) new URL(urlString).openConnection();
        conn.setInstanceFollowRedirects(true);
        conn.setConnectTimeout(30000);
        conn.setReadTimeout(forDownload ? 60000 : 45000);
        conn.setRequestProperty("User-Agent", USER_AGENT);
        conn.setRequestProperty("Accept", "*/*");
        conn.connect();
        int code = conn.getResponseCode();
        if (code >= 300 && code < 400) {
            String location = conn.getHeaderField("Location");
            conn.disconnect();
            if (location == null || location.isEmpty()) throw new IllegalStateException("重定向缺少地址");
            String current = location;
            for (int i = 0; i < 8; i++) {
                HttpURLConnection next = (HttpURLConnection) new URL(current).openConnection();
                next.setInstanceFollowRedirects(true);
                next.setConnectTimeout(30000);
                next.setReadTimeout(forDownload ? 60000 : 45000);
                next.setRequestProperty("User-Agent", USER_AGENT);
                next.connect();
                int c = next.getResponseCode();
                if (c >= 300 && c < 400) {
                    String loc = next.getHeaderField("Location");
                    next.disconnect();
                    if (loc == null || loc.isEmpty()) throw new IllegalStateException("重定向缺少地址");
                    current = new URL(new URL(current), loc).toString();
                    continue;
                }
                if (c != 200) {
                    next.disconnect();
                    throw new IllegalStateException("更新服务器返回 HTTP " + c);
                }
                return next;
            }
            throw new IllegalStateException("更新地址重定向过多");
        }
        if (code != 200) {
            conn.disconnect();
            throw new IllegalStateException("更新服务器返回 HTTP " + code);
        }
        return conn;
    }

    private String fetchManifestText(String url, boolean allowHttp) throws Exception {
        if (!allowedUrl(url, allowHttp)) throw new IllegalArgumentException("更新地址不受信任");
        Request request = new Request.Builder()
                .url(url)
                .header("User-Agent", USER_AGENT)
                .header("Accept", "application/json, */*")
                .header("Cache-Control", "no-cache")
                .build();
        try (Response response = manifestClient.newCall(request).execute()) {
            if (!response.isSuccessful()) throw new IllegalStateException("更新服务器返回 HTTP " + response.code());
            ResponseBody body = response.body();
            if (body == null) throw new IllegalStateException("更新服务器没有返回内容");
            return body.string();
        }
    }

    /* 并发请求一组清单地址：谁先成功用谁；全部失败或超时抛出原因 */
    private String firstManifest(String[] urls, boolean allowHttp, long timeoutMs) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(urls.length);
        try {
            CompletionService<String> cs = new ExecutorCompletionService<>(pool);
            for (final String url : urls) {
                cs.submit(new Callable<String>() {
                    @Override
                    public String call() throws Exception {
                        return fetchManifestText(url, allowHttp);
                    }
                });
            }
            long deadline = System.currentTimeMillis() + timeoutMs;
            Exception last = null;
            for (int i = 0; i < urls.length; i++) {
                long left = deadline - System.currentTimeMillis();
                if (left <= 0) break;
                Future<String> f = cs.poll(left, TimeUnit.MILLISECONDS);
                if (f == null) break;
                try {
                    String text = f.get();
                    if (text != null && !text.trim().isEmpty()) return text;
                } catch (ExecutionException ee) {
                    Throwable cause = ee.getCause();
                    last = cause instanceof Exception ? (Exception) cause : ee;
                }
            }
            throw last != null ? last : new IllegalStateException("连接更新服务器超时");
        } finally {
            pool.shutdownNow();
        }
    }

    private String fetchManifestJson(String explicitUrl, boolean allowHttp) throws Exception {
        if (explicitUrl != null && !explicitUrl.isEmpty()) return fetchText(explicitUrl);
        try {
            return firstManifest(MANIFEST_PRIMARY, allowHttp, 7000);
        } catch (Exception primary) {
            try {
                return firstManifest(MANIFEST_FALLBACK, allowHttp, 7000);
            } catch (Exception fallback) {
                throw new IllegalStateException("无法连接更新服务器，请检查网络后重试");
            }
        }
    }

    private String fetchText(String urlString) throws Exception {
        Exception last = null;
        for (int attempt = 1; attempt <= 3; attempt++) {
            HttpURLConnection conn = null;
            try {
                conn = openConnection(urlString, false);
                try (BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream(), StandardCharsets.UTF_8))) {
                    StringBuilder sb = new StringBuilder();
                    String line;
                    while ((line = reader.readLine()) != null) {
                        sb.append(line).append('\n');
                        if (sb.length() > 2 * 1024 * 1024) throw new IllegalStateException("更新清单过大");
                    }
                    return sb.toString();
                }
            } catch (Exception e) {
                last = e;
                if (attempt < 3) Thread.sleep(700L * attempt);
            } finally {
                if (conn != null) conn.disconnect();
            }
        }
        throw last == null ? new IllegalStateException("更新清单读取失败") : last;
    }

    private static String bytesToHex(byte[] bytes) {
        StringBuilder sb = new StringBuilder(bytes.length * 2);
        for (byte b : bytes) sb.append(String.format(Locale.US, "%02x", b & 0xff));
        return sb.toString();
    }

    private static String sha256(File file) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        try (InputStream in = new FileInputStream(file)) {
            byte[] buf = new byte[64 * 1024];
            int n;
            while ((n = in.read(buf)) != -1) digest.update(buf, 0, n);
        }
        return bytesToHex(digest.digest());
    }

    private static long[] parseContentRange(String header) {
        if (header == null) return null;
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("^bytes (\\d+)-(\\d+)/(\\d+|\\*)$").matcher(header.trim());
        if (!m.matches()) return null;
        long start = Long.parseLong(m.group(1));
        long end = Long.parseLong(m.group(2));
        long total = "*".equals(m.group(3)) ? 0 : Long.parseLong(m.group(3));
        return new long[]{start, end, total};
    }

    private void emitProgress(long received, long total, int threads, boolean verifying) {
        JSObject p = new JSObject();
        p.put("received", received);
        p.put("total", total > 0 ? total : 0);
        p.put("percent", total > 0 ? Math.min(100, Math.round(received * 100.0 / total)) : 0);
        if (threads > 1) p.put("threads", threads);
        if (verifying) p.put("verifying", true);
        notifyListeners("downloadProgress", p);
    }

    @PluginMethod
    public void check(final PluginCall call) {
        final String manifestUrl = call.getString("manifestUrl", null);
        final boolean allowHttp = Boolean.TRUE.equals(call.getBoolean("allowHttp", false));
        if (manifestUrl != null && !manifestUrl.isEmpty() && !allowedUrl(manifestUrl, allowHttp)) {
            call.reject("更新地址不受信任");
            return;
        }
        executor.execute(new Runnable() {
            @Override
            public void run() {
                try {
                    JSONObject manifest = new JSONObject(fetchManifestJson(manifestUrl, allowHttp));
                    String latest = manifest.optString("version", "").replaceFirst("^v", "");
                    if (latest.isEmpty()) throw new IllegalStateException("更新清单缺少版本号");
                    String current = currentVersion();
                    boolean available = compareVersions(latest, current) > 0;
                    JSONObject assets = manifest.optJSONObject("assets");
                    JSONObject android = assets != null ? assets.optJSONObject("android") : null;
                    List<String> urls = new ArrayList<>();
                    if (available && android != null && !android.optString("url", "").isEmpty()) {
                        String primary = android.optString("url", "");
                        if (allowedUrl(primary, allowHttp)) urls.add(primary);
                        JSONArray mirrors = android.optJSONArray("mirrors");
                        if (mirrors != null) {
                            for (int i = 0; i < mirrors.length(); i++) {
                                String m = mirrors.optString(i, "");
                                if (allowedUrl(m, allowHttp) && !urls.contains(m)) urls.add(m);
                            }
                        }
                    }
                    pendingUrls = Collections.unmodifiableList(urls);
                    pendingSha256 = available && urls.isEmpty() ? null : android == null ? null : android.optString("sha256", "").toLowerCase(Locale.US);
                    pendingName = android == null ? null : android.optString("name", "update.apk");
                    pendingSize = android == null ? 0 : android.optLong("size", 0);
                    JSObject result = new JSObject();
                    result.put("ok", true);
                    result.put("current", current);
                    result.put("latest", latest);
                    result.put("available", available);
                    result.put("publishedAt", manifest.optString("publishedAt", ""));
                    JSONArray notesOut = new JSONArray();
                    Object notes = manifest.opt("notes");
                    if (notes instanceof JSONArray) {
                        notesOut = (JSONArray) notes;
                    } else if (notes instanceof String) {
                        for (String line : ((String) notes).split("\\r?\\n")) {
                            if (!line.trim().isEmpty()) notesOut.put(line.trim());
                        }
                    }
                    result.put("notes", notesOut);
                    result.put("unsupportedPlatform", available && urls.isEmpty());
                    if (!urls.isEmpty()) {
                        result.put("size", pendingSize);
                        result.put("assetName", pendingName);
                    }
                    call.resolve(result);
                } catch (Exception e) {
                    call.reject("检查更新失败: " + message(e), e);
                }
            }
        });
    }

    private static class SourceProbe {
        String url;
        boolean rangeSupported;
        long total;
        long bytes;
        long elapsed;
        String error;
        double speed() { return (double) bytes / Math.max(1L, elapsed); }
    }

    private SourceProbe probeSource(String url, long expectedSize) {
        SourceProbe p = new SourceProbe();
        p.url = url;
        long started = System.currentTimeMillis();
        try {
            Request request = new Request.Builder()
                    .url(url)
                    .header("User-Agent", USER_AGENT)
                    .header("Range", "bytes=0-" + (PROBE_BYTES - 1))
                    .build();
            try (Response response = probeClient.newCall(request).execute()) {
                int code = response.code();
                long total = 0;
                boolean range = false;
                if (code == 206) {
                    long[] cr = parseContentRange(response.header("Content-Range"));
                    if (cr == null || cr[0] != 0) throw new IllegalStateException("下载源返回的分块范围不正确");
                    range = true;
                    total = cr[2];
                } else if (code == 200) {
                    ResponseBody body = response.body();
                    total = body == null ? 0 : body.contentLength();
                } else {
                    throw new IllegalStateException("下载源返回 HTTP " + code);
                }
                if (expectedSize > 0 && total > 0 && total != expectedSize) throw new IllegalStateException("下载源文件大小不一致");
                if (response.body() == null) throw new IllegalStateException("下载源没有返回数据");
                try (InputStream in = response.body().byteStream()) {
                    byte[] buf = new byte[16 * 1024];
                    int n;
                    while ((n = in.read(buf)) != -1) {
                        p.bytes += n;
                        if (p.bytes >= PROBE_BYTES || (total > 0 && p.bytes >= total)) break;
                    }
                }
                if (p.bytes <= 0) throw new IllegalStateException("下载源没有返回数据");
                p.rangeSupported = range;
                p.total = total;
                p.elapsed = Math.max(1, System.currentTimeMillis() - started);
                return p;
            }
        } catch (Exception e) {
            p.error = message(e);
            p.elapsed = Math.max(1, System.currentTimeMillis() - started);
            return p;
        }
    }

    private List<SourceProbe> probeAll(List<String> urls, long expectedSize) throws Exception {
        ExecutorService pool = Executors.newFixedThreadPool(Math.min(4, Math.max(1, urls.size())));
        try {
            List<Future<SourceProbe>> futures = new ArrayList<>();
            for (final String url : urls) {
                futures.add(pool.submit(() -> probeSource(url, expectedSize)));
            }
            List<SourceProbe> results = new ArrayList<>();
            for (Future<SourceProbe> f : futures) {
                try {
                    results.add(f.get(25, TimeUnit.SECONDS));
                } catch (Exception e) {
                    SourceProbe p = new SourceProbe();
                    p.error = message(e);
                    results.add(p);
                }
            }
            return results;
        } finally {
            pool.shutdownNow();
        }
    }

    private void downloadChunk(int index, List<String> urls, File partsDir, long start, long end, AtomicLongArray progress) throws Exception {
        long expected = end - start + 1;
        File target = new File(partsDir, "part-" + index + ".bin");
        if (target.exists() && target.length() == expected) {
            progress.set(index, expected);
            return;
        }
        File tmp = new File(partsDir, "part-" + index + ".tmp");
        Exception last = null;
        for (String url : urls) {
            for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
                progress.set(index, 0);
                try {
                    if (tmp.exists() && !tmp.delete()) throw new IllegalStateException("无法清理临时分块");
                    Request request = new Request.Builder()
                            .url(url)
                            .header("User-Agent", USER_AGENT)
                            .header("Range", "bytes=" + start + "-" + end)
                            .build();
                    try (Response response = downloadClient.newCall(request).execute()) {
                        if (response.code() != 206) throw new IllegalStateException("下载源未返回 206 分块（HTTP " + response.code() + "）");
                        long[] cr = parseContentRange(response.header("Content-Range"));
                        if (cr == null || cr[0] != start || cr[1] != end) throw new IllegalStateException("下载源返回的分块范围不正确");
                        long received = 0;
                        ResponseBody body = response.body();
                        if (body == null) throw new IllegalStateException("下载源没有返回数据");
                        try (InputStream in = new BufferedInputStream(body.byteStream()); OutputStream out = new FileOutputStream(tmp)) {
                            byte[] buf = new byte[64 * 1024];
                            int n;
                            while ((n = in.read(buf)) != -1) {
                                out.write(buf, 0, n);
                                received += n;
                                progress.set(index, received);
                                if (received > expected) throw new IllegalStateException("分块数据过多");
                            }
                        }
                        if (received != expected) throw new IllegalStateException("分块下载不完整");
                        if (target.exists() && !target.delete()) throw new IllegalStateException("无法替换旧分块");
                        if (!tmp.renameTo(target)) {
                            try (InputStream in = new FileInputStream(tmp); OutputStream out = new FileOutputStream(target)) {
                                byte[] buf = new byte[64 * 1024];
                                int n;
                                while ((n = in.read(buf)) != -1) out.write(buf, 0, n);
                            }
                            if (!tmp.delete()) tmp.deleteOnExit();
                        }
                        progress.set(index, expected);
                        return;
                    }
                } catch (Exception e) {
                    last = e;
                    progress.set(index, 0);
                    if (tmp.exists()) tmp.delete();
                    if (attempt < MAX_ATTEMPTS) Thread.sleep(800L * attempt);
                }
            }
        }
        throw new Exception("分块下载失败: " + message(last));
    }

    private void downloadChunks(List<String> urls, File finalFile, long total) throws Exception {
        File partsDir = new File(finalFile.getParentFile(), finalFile.getName() + ".parts");
        if (!partsDir.exists() && !partsDir.mkdirs()) throw new IllegalStateException("无法创建分块目录");
        final int count = (int) Math.ceil((double) total / CHUNK_SIZE);
        final AtomicLongArray progress = new AtomicLongArray(count);
        for (int i = 0; i < count; i++) {
            long expected = Math.min(CHUNK_SIZE, total - (long) i * CHUNK_SIZE);
            File part = new File(partsDir, "part-" + i + ".bin");
            if (part.exists() && part.length() == expected) progress.set(i, expected);
            else if (part.exists()) part.delete();
        }
        final AtomicInteger nextIndex = new AtomicInteger(0);
        final AtomicReference<Exception> failure = new AtomicReference<>();
        final AtomicBoolean done = new AtomicBoolean(false);
        Thread reporter = new Thread(() -> {
            while (!done.get()) {
                long sum = 0;
                for (int i = 0; i < count; i++) sum += progress.get(i);
                emitProgress(sum, total, DOWNLOAD_THREADS, false);
                try { Thread.sleep(300); } catch (InterruptedException e) { break; }
            }
        });
        reporter.setDaemon(true);
        reporter.start();
        ExecutorService pool = Executors.newFixedThreadPool(DOWNLOAD_THREADS);
        try {
            for (int w = 0; w < DOWNLOAD_THREADS; w++) {
                pool.submit(() -> {
                    while (failure.get() == null) {
                        int i = nextIndex.getAndIncrement();
                        if (i >= count) return;
                        long start = (long) i * CHUNK_SIZE;
                        long expected = Math.min(CHUNK_SIZE, total - start);
                        File existing = new File(partsDir, "part-" + i + ".bin");
                        if (existing.exists() && existing.length() == expected) { progress.set(i, expected); continue; }
                        try {
                            downloadChunk(i, urls, partsDir, start, start + expected - 1, progress);
                        } catch (Exception e) {
                            failure.compareAndSet(null, e);
                            return;
                        }
                    }
                });
            }
            pool.shutdown();
            if (!pool.awaitTermination(2, TimeUnit.HOURS)) {
                pool.shutdownNow();
                throw new IllegalStateException("分块下载超时");
            }
        } finally {
            if (failure.get() != null) pool.shutdownNow();
            done.set(true);
            reporter.interrupt();
            try { reporter.join(1000); } catch (InterruptedException ignored) { /* ignore */ }
        }
        if (failure.get() != null) throw failure.get();
        long totalWritten = 0;
        try (FileOutputStream out = new FileOutputStream(finalFile)) {
            byte[] buf = new byte[64 * 1024];
            for (int i = 0; i < count; i++) {
                File part = new File(partsDir, "part-" + i + ".bin");
                try (InputStream in = new FileInputStream(part)) {
                    int n;
                    while ((n = in.read(buf)) != -1) {
                        out.write(buf, 0, n);
                        totalWritten += n;
                    }
                }
            }
        }
        if (totalWritten != total) throw new IllegalStateException("合并后的更新包大小不正确: " + totalWritten + " / " + total);
        deleteRecursive(partsDir);
        emitProgress(total, total, DOWNLOAD_THREADS, false);
    }

    private void downloadSingle(List<String> urls, File finalFile, long expectedSize) throws Exception {
        File part = new File(finalFile.getPath() + ".part");
        Exception last = null;
        for (String url : urls) {
            for (int attempt = 1; attempt <= MAX_ATTEMPTS; attempt++) {
                try {
                    long offset = part.exists() ? part.length() : 0;
                    if (expectedSize > 0 && offset > expectedSize) {
                        if (!part.delete()) throw new IllegalStateException("无法清理旧的下载文件");
                        offset = 0;
                    }
                    Request.Builder builder = new Request.Builder().url(url).header("User-Agent", USER_AGENT);
                    if (offset > 0) builder.header("Range", "bytes=" + offset + "-");
                    try (Response response = downloadClient.newCall(builder.build()).execute()) {
                        int code = response.code();
                        if (code == 416 && expectedSize > 0 && offset == expectedSize) {
                            if (finalFile.exists()) finalFile.delete();
                            if (!part.renameTo(finalFile)) copyFile(part, finalFile);
                            emitProgress(expectedSize, expectedSize, 1, false);
                            return;
                        }
                        boolean append = false;
                        long total = expectedSize;
                        if (code == 206) {
                            long[] cr = parseContentRange(response.header("Content-Range"));
                            if (cr == null || cr[0] != offset) throw new IllegalStateException("下载源返回的分块范围不正确");
                            append = offset > 0;
                            if (cr[2] > 0) total = cr[2];
                        } else if (code == 200) {
                            append = false;
                            offset = 0;
                            ResponseBody rb = response.body();
                            if (rb != null && rb.contentLength() > 0) total = rb.contentLength();
                        } else {
                            throw new IllegalStateException("下载源返回 HTTP " + code);
                        }
                        ResponseBody body = response.body();
                        if (body == null) throw new IllegalStateException("下载源没有返回数据");
                        long received = offset;
                        long lastEmit = 0;
                        try (InputStream in = new BufferedInputStream(body.byteStream()); FileOutputStream out = new FileOutputStream(part, append)) {
                            byte[] buf = new byte[64 * 1024];
                            int n;
                            while ((n = in.read(buf)) != -1) {
                                out.write(buf, 0, n);
                                received += n;
                                long now = System.currentTimeMillis();
                                if (now - lastEmit > 200) {
                                    lastEmit = now;
                                    emitProgress(received, total > 0 ? total : received, 1, false);
                                }
                            }
                        }
                        if (expectedSize > 0 && received != expectedSize) throw new IllegalStateException("下载不完整: " + received + " / " + expectedSize);
                        if (finalFile.exists() && !finalFile.delete()) throw new IllegalStateException("无法替换旧安装包");
                        if (!part.renameTo(finalFile)) {
                            copyFile(part, finalFile);
                            if (!part.delete()) part.deleteOnExit();
                        }
                        emitProgress(received, total > 0 ? total : received, 1, false);
                        return;
                    }
                } catch (Exception e) {
                    last = e;
                    if (attempt < MAX_ATTEMPTS) Thread.sleep(800L * attempt);
                }
            }
        }
        throw new Exception("下载更新包失败: " + message(last));
    }

    private static void copyFile(File from, File to) throws Exception {
        try (InputStream in = new FileInputStream(from); OutputStream out = new FileOutputStream(to)) {
            byte[] buf = new byte[64 * 1024];
            int n;
            while ((n = in.read(buf)) != -1) out.write(buf, 0, n);
        }
    }

    private static void deleteRecursive(File file) {
        if (file == null || !file.exists()) return;
        File[] children = file.listFiles();
        if (children != null) for (File c : children) deleteRecursive(c);
        //noinspection ResultOfMethodCallIgnored
        file.delete();
    }

    @PluginMethod
    public void downloadAndInstall(final PluginCall call) {
        final List<String> urls = pendingUrls;
        final String sha = pendingSha256;
        final long expectedSize = pendingSize;
        final boolean deferInstall = Boolean.TRUE.equals(call.getBoolean("deferInstall", false));
        if (urls == null || urls.isEmpty()) {
            call.reject("请先检查更新");
            return;
        }
        executor.execute(new Runnable() {
            @Override
            public void run() {
                File outFile = null;
                File dir = null;
                String base = sha != null && sha.length() >= 12 ? sha.substring(0, 12) : "latest";
                try {
                    dir = new File(getContext().getCacheDir(), "updates");
                    if (!dir.exists() && !dir.mkdirs()) throw new IllegalStateException("无法创建更新目录");
                    outFile = new File(dir, "cet6-update-" + base + ".apk");
                    if (outFile.exists() && sha != null && !sha.isEmpty()) {
                        try {
                            if (sha.equalsIgnoreCase(sha256(outFile))) {
                                downloadedApkFile = outFile;
                                if (deferInstall) {
                                    JSObject ready = new JSObject();
                                    ready.put("ok", true);
                                    ready.put("downloaded", true);
                                    ready.put("installReady", true);
                                    call.resolve(ready);
                                    return;
                                }
                                installApk(call, outFile);
                                return;
                            }
                        } catch (Exception ignored) { /* download again */ }
                    }
                    List<SourceProbe> probes = probeAll(urls, expectedSize);
                    List<SourceProbe> good = new ArrayList<>();
                    for (SourceProbe p : probes) if (p.error == null && p.bytes > 0) good.add(p);
                    if (good.isEmpty()) {
                        StringBuilder details = new StringBuilder();
                        for (SourceProbe p : probes) {
                            if (p.error == null) continue;
                            if (details.length() > 0) details.append("；");
                            details.append(p.error);
                        }
                        throw new IllegalStateException("所有下载源都无法连接：" + details);
                    }
                    Collections.sort(good, new Comparator<SourceProbe>() {
                        @Override
                        public int compare(SourceProbe a, SourceProbe b) {
                            return Double.compare(b.speed(), a.speed());
                        }
                    });
                    List<String> ordered = new ArrayList<>();
                    List<String> rangeUrls = new ArrayList<>();
                    long total = expectedSize;
                    for (SourceProbe p : good) {
                        ordered.add(p.url);
                        if (p.rangeSupported && total > 0 && p.total == total && !rangeUrls.contains(p.url)) rangeUrls.add(p.url);
                    }
                    if (total <= 0) {
                        for (SourceProbe p : good) if (p.total > 0) { total = p.total; break; }
                    }
                    Exception parallelError = null;
                    if (!rangeUrls.isEmpty() && total > 0) {
                        try {
                            downloadChunks(rangeUrls, outFile, total);
                        } catch (Exception e) {
                            parallelError = e;
                        }
                    }
                    if (parallelError != null || rangeUrls.isEmpty()) {
                        try {
                            downloadSingle(ordered, outFile, total);
                            deleteRecursive(new File(outFile.getParentFile(), outFile.getName() + ".parts"));
                        } catch (Exception singleError) {
                            if (parallelError != null) {
                                throw new IllegalStateException(message(parallelError) + "；备用单连接下载也失败：" + message(singleError));
                            }
                            throw singleError;
                        }
                    }
                    if (sha != null && !sha.isEmpty()) {
                        String actual = sha256(outFile);
                        if (!sha.equalsIgnoreCase(actual)) {
                            //noinspection ResultOfMethodCallIgnored
                            outFile.delete();
                            deleteRecursive(new File(outFile.getParentFile(), outFile.getName() + ".parts"));
                            File part = new File(outFile.getPath() + ".part");
                            //noinspection ResultOfMethodCallIgnored
                            part.delete();
                            throw new SecurityException("更新包校验失败（SHA-256 不一致），已取消安装");
                        }
                    }
                    emitProgress(outFile.length(), outFile.length(), DOWNLOAD_THREADS, true);
                    downloadedApkFile = outFile;
                    if (deferInstall) {
                        JSObject ready = new JSObject();
                        ready.put("ok", true);
                        ready.put("downloaded", true);
                        ready.put("installReady", true);
                        call.resolve(ready);
                        return;
                    }
                    installApk(call, outFile);
                } catch (Exception e) {
                    call.reject("下载更新包失败: " + message(e), e);
                }
            }
        });
    }

    @PluginMethod
    public void installDownloaded(final PluginCall call) {
        File apk = downloadedApkFile;
        if (apk == null || !apk.exists()) {
            File dir = new File(getContext().getCacheDir(), "updates");
            File[] files = dir.listFiles();
            if (files != null) {
                long newest = -1;
                for (File f : files) {
                    String name = f.getName();
                    if (name.startsWith("cet6-update-") && name.endsWith(".apk") && f.isFile() && f.lastModified() > newest) {
                        newest = f.lastModified();
                        apk = f;
                    }
                }
            }
        }
        if (apk == null || !apk.exists()) {
            call.reject("更新包尚未下载完成");
            return;
        }
        installApk(call, apk);
    }

    private void installApk(final PluginCall call, final File apkFile) {
        final Activity activity = getActivity();
        if (activity == null) {
            call.reject("无法打开系统安装界面");
            return;
        }
        final String packageName = activity.getPackageName();
        activity.runOnUiThread(new Runnable() {
            @Override
            public void run() {
                try {
                    if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O
                            && !activity.getPackageManager().canRequestPackageInstalls()) {
                        try {
                            Intent settings = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                                    Uri.parse("package:" + packageName));
                            settings.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                            activity.startActivity(settings);
                        } catch (Exception ignored) {
                            // 打不开设置页时仍返回 needsPermission，让页面提示用户手动授权
                        }
                        JSObject result = new JSObject();
                        result.put("ok", false);
                        result.put("needsPermission", true);
                        result.put("error", "需要允许安装未知应用");
                        call.resolve(result);
                        return;
                    }
                    Uri uri = FileProvider.getUriForFile(activity, packageName + ".fileprovider", apkFile);
                    Intent intent = new Intent(Intent.ACTION_VIEW);
                    intent.setDataAndType(uri, "application/vnd.android.package-archive");
                    intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
                    activity.startActivity(intent);
                    JSObject result = new JSObject();
                    result.put("ok", true);
                    result.put("installing", true);
                    call.resolve(result);
                } catch (Exception e) {
                    call.reject("启动系统安装界面失败: " + message(e), e);
                }
            }
        });
    }

    @Override
    protected void handleOnDestroy() {
        executor.shutdownNow();
        super.handleOnDestroy();
    }
}
