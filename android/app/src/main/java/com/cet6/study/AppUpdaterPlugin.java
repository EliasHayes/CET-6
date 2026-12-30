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
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * 应用内更新：检查 GitHub 最新 Release 的 update.json，下载并校验 APK 后交给系统安装器。
 * 版本清单与安装包均来自本仓库的 GitHub Release，不经过第三方服务器。
 */
@CapacitorPlugin(name = "AppUpdater")
public class AppUpdaterPlugin extends Plugin {
    private static final String DEFAULT_MANIFEST = "https://github.com/EliasHayes/CET-6/releases/latest/download/update.json";
    private static final String USER_AGENT = "CET6-Study-Updater";
    private final ExecutorService executor = Executors.newSingleThreadExecutor();

    private volatile String pendingUrl = null;
    private volatile String pendingSha256 = null;
    private volatile String pendingName = null;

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

    private HttpURLConnection openConnection(String urlString, boolean forDownload) throws Exception {
        HttpURLConnection conn = (HttpURLConnection) new URL(urlString).openConnection();
        conn.setInstanceFollowRedirects(true);
        conn.setConnectTimeout(20000);
        conn.setReadTimeout(forDownload ? 30000 : 20000);
        conn.setRequestProperty("User-Agent", USER_AGENT);
        conn.setRequestProperty("Accept", "*/*");
        conn.connect();
        int code = conn.getResponseCode();
        if (code >= 300 && code < 400) {
            String location = conn.getHeaderField("Location");
            conn.disconnect();
            if (location == null || location.isEmpty()) throw new IllegalStateException("重定向缺少地址");
            // 最多跟随 8 次；GitHub Release 资产会重定向到 objects.githubusercontent.com
            String current = location;
            for (int i = 0; i < 8; i++) {
                HttpURLConnection next = (HttpURLConnection) new URL(current).openConnection();
                next.setInstanceFollowRedirects(true);
                next.setConnectTimeout(20000);
                next.setReadTimeout(forDownload ? 30000 : 20000);
                next.setRequestProperty("User-Agent", USER_AGENT);
                next.connect();
                int c = next.getResponseCode();
                if (c >= 300 && c < 400) {
                    String loc = next.getHeaderField("Location");
                    next.disconnect();
                    if (loc == null || loc.isEmpty()) throw new IllegalStateException("重定向缺少地址");
                    current = loc;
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

    private String fetchText(String urlString) throws Exception {
        HttpURLConnection conn = openConnection(urlString, false);
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(conn.getInputStream(), StandardCharsets.UTF_8))) {
            StringBuilder sb = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                sb.append(line).append('\n');
                if (sb.length() > 2 * 1024 * 1024) throw new IllegalStateException("更新清单过大");
            }
            return sb.toString();
        } finally {
            conn.disconnect();
        }
    }

    private static String bytesToHex(byte[] bytes) {
        StringBuilder sb = new StringBuilder(bytes.length * 2);
        for (byte b : bytes) sb.append(String.format(Locale.US, "%02x", b & 0xff));
        return sb.toString();
    }

    @PluginMethod
    public void check(final PluginCall call) {
        final String manifestUrl = call.getString("manifestUrl", DEFAULT_MANIFEST);
        final boolean allowHttp = Boolean.TRUE.equals(call.getBoolean("allowHttp", false));
        if (!manifestUrl.startsWith("https://") && !(allowHttp && manifestUrl.startsWith("http://"))) {
            call.reject("更新地址不受信任");
            return;
        }
        executor.execute(new Runnable() {
            @Override
            public void run() {
                try {
                    JSONObject manifest = new JSONObject(fetchText(manifestUrl));
                    String latest = manifest.optString("version", "").replaceFirst("^v", "");
                    if (latest.isEmpty()) throw new IllegalStateException("更新清单缺少版本号");
                    String current = currentVersion();
                    boolean available = compareVersions(latest, current) > 0;
                    JSONObject assets = manifest.optJSONObject("assets");
                    JSONObject android = assets != null ? assets.optJSONObject("android") : null;
                    pendingUrl = null;
                    pendingSha256 = null;
                    pendingName = null;
                    if (available && android != null && !android.optString("url", "").isEmpty()) {
                        pendingUrl = android.optString("url", "");
                        pendingSha256 = android.optString("sha256", "").toLowerCase(Locale.US);
                        pendingName = android.optString("name", "update.apk");
                    }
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
                    result.put("unsupportedPlatform", available && pendingUrl == null);
                    if (pendingUrl != null) {
                        result.put("size", android.optLong("size", 0));
                        result.put("assetName", pendingName);
                    }
                    call.resolve(result);
                } catch (Exception e) {
                    call.reject("检查更新失败: " + (e.getMessage() == null ? e.toString() : e.getMessage()), e);
                }
            }
        });
    }

    @PluginMethod
    public void downloadAndInstall(final PluginCall call) {
        final String urlString = pendingUrl;
        final String sha = pendingSha256;
        if (urlString == null || urlString.isEmpty()) {
            call.reject("请先检查更新");
            return;
        }
        executor.execute(new Runnable() {
            @Override
            public void run() {
                File outFile = null;
                HttpURLConnection conn = null;
                try {
                    File dir = new File(getContext().getCacheDir(), "updates");
                    if (!dir.exists() && !dir.mkdirs()) throw new IllegalStateException("无法创建更新目录");
                    outFile = new File(dir, "cet6-update.apk");
                    conn = openConnection(urlString, true);
                    long total = conn.getContentLengthLong();
                    long received = 0;
                    long lastEmit = 0;
                    MessageDigest digest = MessageDigest.getInstance("SHA-256");
                    try (InputStream in = new BufferedInputStream(conn.getInputStream());
                         FileOutputStream out = new FileOutputStream(outFile)) {
                        byte[] buf = new byte[64 * 1024];
                        int n;
                        while ((n = in.read(buf)) != -1) {
                            out.write(buf, 0, n);
                            digest.update(buf, 0, n);
                            received += n;
                            long now = System.currentTimeMillis();
                            if (now - lastEmit > 120) {
                                lastEmit = now;
                                JSObject p = new JSObject();
                                p.put("received", received);
                                p.put("total", total > 0 ? total : 0);
                                p.put("percent", total > 0 ? Math.min(100, Math.round(received * 100.0 / total)) : 0);
                                notifyListeners("downloadProgress", p);
                            }
                        }
                    }
                    String actual = bytesToHex(digest.digest());
                    if (sha != null && !sha.isEmpty() && !sha.equalsIgnoreCase(actual)) {
                        //noinspection ResultOfMethodCallIgnored
                        outFile.delete();
                        throw new SecurityException("更新包校验失败（SHA-256 不一致），已取消安装");
                    }
                    JSObject verifying = new JSObject();
                    verifying.put("received", received);
                    verifying.put("total", total > 0 ? total : received);
                    verifying.put("percent", 100);
                    verifying.put("verifying", true);
                    notifyListeners("downloadProgress", verifying);
                    installApk(call, outFile);
                } catch (Exception e) {
                    if (outFile != null) {
                        //noinspection ResultOfMethodCallIgnored
                        outFile.delete();
                    }
                    call.reject("下载更新包失败: " + (e.getMessage() == null ? e.toString() : e.getMessage()), e);
                } finally {
                    if (conn != null) conn.disconnect();
                }
            }
        });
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
                    call.reject("启动系统安装界面失败: " + (e.getMessage() == null ? e.toString() : e.getMessage()), e);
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
