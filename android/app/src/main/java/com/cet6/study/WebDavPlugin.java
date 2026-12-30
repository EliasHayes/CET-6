package com.cet6.study;

import android.util.Base64;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

import okhttp3.MediaType;
import okhttp3.OkHttpClient;
import okhttp3.Request;
import okhttp3.RequestBody;
import okhttp3.Response;
import okhttp3.ResponseBody;

/**
 * 为网页层提供 WebDAV 请求能力（坚果云同步），避免 WebView 的跨域限制。
 * 只允许 https 与本机测试地址，支持 GET / PUT / MKCOL / PROPFIND / HEAD。
 *
 * 使用 OkHttp 而不是 HttpURLConnection：Android 自带的 HttpURLConnection
 * 会拒绝 MKCOL 等自定义 WebDAV 方法（稳定复现为 "but was MKCOL"）。
 */
@CapacitorPlugin(name = "WebDavSync")
public class WebDavPlugin extends Plugin {
    private static final int MAX_RESPONSE = 30 * 1024 * 1024;
    private static final MediaType JSON = MediaType.parse("application/json; charset=utf-8");
    private final ExecutorService executor = Executors.newSingleThreadExecutor();
    private final OkHttpClient httpClient = new OkHttpClient.Builder()
            .followRedirects(false)
            .followSslRedirects(false)
            .connectTimeout(20, TimeUnit.SECONDS)
            .readTimeout(30, TimeUnit.SECONDS)
            .writeTimeout(30, TimeUnit.SECONDS)
            .build();

    private static boolean trusted(String url) {
        if (url == null) return false;
        if (url.startsWith("https://")) return true;
        return url.startsWith("http://127.0.0.1") || url.startsWith("http://localhost") || url.startsWith("http://10.0.2.2");
    }

    @PluginMethod
    public void request(final PluginCall call) {
        final String method = call.getString("method", "GET").toUpperCase(Locale.US);
        final String url = call.getString("url", "");
        final String username = call.getString("username", "");
        final String password = call.getString("password", "");
        final String body = call.getString("body", "");
        List<String> allowed = Arrays.asList("GET", "PUT", "MKCOL", "PROPFIND", "HEAD");
        if (!allowed.contains(method)) {
            call.reject("不支持的请求方法");
            return;
        }
        if (!trusted(url)) {
            call.reject("WebDAV 地址必须是 https（本机测试地址除外）");
            return;
        }
        if (body != null && body.length() > MAX_RESPONSE) {
            call.reject("同步数据过大");
            return;
        }
        executor.execute(new Runnable() {
            @Override
            public void run() {
                try {
                    String currentUrl = url;
                    int status = 0;
                    String responseBody = "";
                    for (int redirects = 0; redirects <= 5; redirects++) {
                        Request.Builder builder = new Request.Builder()
                                .url(currentUrl)
                                .header("User-Agent", "CET6-Study-Sync")
                                .header("Accept", "application/json, */*")
                                .header("Content-Type", "application/json; charset=utf-8");
                        if (!username.isEmpty() || !password.isEmpty()) {
                            String auth = username + ":" + password;
                            builder.header("Authorization", "Basic " + Base64.encodeToString(
                                    auth.getBytes(StandardCharsets.UTF_8), Base64.NO_WRAP));
                        }
                        RequestBody requestBody = "PUT".equals(method)
                                ? RequestBody.create(body == null ? "" : body, JSON)
                                : null;
                        builder.method(method, requestBody);
                        try (Response response = httpClient.newCall(builder.build()).execute()) {
                            status = response.code();
                            if ((status == 301 || status == 302 || status == 303 || status == 307 || status == 308)
                                    && redirects < 5) {
                                String location = response.header("Location");
                                if (location != null && !location.isEmpty()) {
                                    okhttp3.HttpUrl resolved = response.request().url().resolve(location);
                                    if (resolved == null) throw new IllegalStateException("WebDAV 重定向地址无效");
                                    String next = resolved.toString();
                                    if (!trusted(next)) throw new IllegalStateException("WebDAV 重定向到不受信任的地址");
                                    currentUrl = next;
                                    continue;
                                }
                            }
                            ResponseBody responseBodyObj = response.body();
                            if (responseBodyObj != null) responseBody = readLimited(responseBodyObj.byteStream());
                            break;
                        }
                    }
                    JSObject result = new JSObject();
                    result.put("ok", true);
                    result.put("status", status);
                    result.put("body", responseBody);
                    call.resolve(result);
                } catch (Exception e) {
                    call.reject("WebDAV 请求失败: " + (e.getMessage() == null ? e.toString() : e.getMessage()), e);
                }
            }
        });
    }

    private static String readLimited(InputStream is) throws Exception {
        if (is == null) return "";
        try (InputStream in = is; ByteArrayOutputStream out = new ByteArrayOutputStream()) {
            byte[] buf = new byte[16 * 1024];
            int n, total = 0;
            while ((n = in.read(buf)) != -1) {
                total += n;
                if (total > MAX_RESPONSE) throw new IllegalStateException("云端返回数据过大");
                out.write(buf, 0, n);
            }
            return new String(out.toByteArray(), StandardCharsets.UTF_8);
        }
    }

    @Override
    protected void handleOnDestroy() {
        executor.shutdownNow();
        httpClient.dispatcher().executorService().shutdown();
        httpClient.connectionPool().evictAll();
        super.handleOnDestroy();
    }
}
