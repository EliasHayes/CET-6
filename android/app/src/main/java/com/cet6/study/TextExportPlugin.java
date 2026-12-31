package com.cet6.study;

import android.content.ContentResolver;
import android.content.ContentValues;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.MediaStore;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.io.File;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

/**
 * 把网页层传入的文本保存为 TXT 文件（生词本导出）。
 * Android 10+ 写入系统「下载」目录（MediaStore，无需存储权限）；旧版本写入应用外部下载目录。
 */
@CapacitorPlugin(name = "TextExport")
public class TextExportPlugin extends Plugin {
    @PluginMethod
    public void save(PluginCall call) {
        String filename = call.getString("filename", "CET6-vocab.txt");
        String content = call.getString("content", "");
        try {
            byte[] data = content.getBytes(StandardCharsets.UTF_8);
            String path;
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                ContentValues values = new ContentValues();
                values.put(MediaStore.MediaColumns.DISPLAY_NAME, filename);
                values.put(MediaStore.MediaColumns.MIME_TYPE, "text/plain");
                values.put(MediaStore.MediaColumns.RELATIVE_PATH, Environment.DIRECTORY_DOWNLOADS);
                values.put(MediaStore.MediaColumns.IS_PENDING, 1);
                ContentResolver resolver = getContext().getContentResolver();
                Uri uri = resolver.insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, values);
                if (uri == null) {
                    call.reject("无法在下载目录创建文件");
                    return;
                }
                OutputStream out = resolver.openOutputStream(uri);
                if (out == null) {
                    call.reject("无法写入下载文件");
                    return;
                }
                out.write(data);
                out.close();
                values.clear();
                values.put(MediaStore.MediaColumns.IS_PENDING, 0);
                resolver.update(uri, values, null, null);
                path = Environment.DIRECTORY_DOWNLOADS + "/" + filename;
            } else {
                File dir = getContext().getExternalFilesDir(Environment.DIRECTORY_DOWNLOADS);
                if (dir == null) {
                    call.reject("无法访问存储目录");
                    return;
                }
                if (!dir.exists()) dir.mkdirs();
                File file = new File(dir, filename);
                FileOutputStream fos = new FileOutputStream(file);
                fos.write(data);
                fos.close();
                path = file.getAbsolutePath();
            }
            JSObject ret = new JSObject();
            ret.put("path", path);
            call.resolve(ret);
        } catch (Exception e) {
            call.reject("导出失败：" + e.getMessage());
        }
    }
}
