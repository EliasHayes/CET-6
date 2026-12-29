package com.cet6.listening;

import android.app.Activity;
import android.content.ActivityNotFoundException;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.ViewGroup;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

public class MainActivity extends Activity {

    private WebView web;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        web = new WebView(this);
        web.setLayoutParams(new ViewGroup.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        setContentView(web);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);          // localStorage：断点续听 / 主题 / 中文开关
        s.setAllowFileAccess(true);            // file:///android_asset 下的音频与 PDF
        s.setAllowContentAccess(true);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);

        web.setWebViewClient(new WebViewClient() {
            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                Uri u = request.getUrl();
                String path = u.getPath();
                if (path != null && path.toLowerCase().endsWith(".pdf")) {
                    openPdfFromAssets(path);
                    return true;
                }
                return false;
            }
        });
        web.setWebChromeClient(new WebChromeClient());

        web.loadUrl("file:///android_asset/index.html");
    }

    /** 把 assets 里的 PDF 复制到缓存目录，再交给系统 PDF 阅读器打开。 */
    private void openPdfFromAssets(String assetPath) {
        // WebView 用 file:///android_asset/index.html 作基地址，相对链接会解析成
        // file:///android_asset/papers/x.pdf，path 因此带 "/android_asset/" 前缀，必须剥掉。
        String rel = assetPath == null ? "" : assetPath;
        int idx = rel.indexOf("android_asset/");
        if (idx >= 0) rel = rel.substring(idx + "android_asset/".length());
        int cut = indexOfAny(rel, '?', '#');
        if (cut >= 0) rel = rel.substring(0, cut);
        while (rel.startsWith("/")) rel = rel.substring(1);
        String name = rel.substring(rel.lastIndexOf('/') + 1);
        File dir = new File(getCacheDir(), "pdf");
        if (!dir.exists() && !dir.mkdirs()) {
            toast("无法创建缓存目录");
            return;
        }
        File out = new File(dir, name);
        if (!out.exists() || out.length() == 0) {
            try (InputStream in = getAssets().open(rel);
                 OutputStream os = new FileOutputStream(out)) {
                byte[] buf = new byte[65536];
                int n;
                while ((n = in.read(buf)) > 0) {
                    os.write(buf, 0, n);
                }
            } catch (IOException e) {
                toast("读取试卷失败：" + e.getMessage());
                return;
            }
        }
        Uri content = Uri.parse("content://" + AssetProvider.AUTHORITY + "/" + name);
        Intent it = new Intent(Intent.ACTION_VIEW);
        it.setDataAndType(content, "application/pdf");
        it.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try {
            startActivity(it);
        } catch (ActivityNotFoundException e) {
            toast("未找到 PDF 阅读器，请先安装一个");
        }
    }

    private static int indexOfAny(String s, char a, char b) {
        int i = s.indexOf(a);
        int j = s.indexOf(b);
        if (i < 0) return j;
        if (j < 0) return i;
        return Math.min(i, j);
    }

    private void toast(String msg) {
        Toast.makeText(this, msg, Toast.LENGTH_LONG).show();
    }

    @Override
    public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_BACK && web != null && web.canGoBack()) {
            web.goBack();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (web != null) {
            web.onPause();
        }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) {
            web.onResume();
        }
    }

    @Override
    protected void onDestroy() {
        if (web != null) {
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }
}
