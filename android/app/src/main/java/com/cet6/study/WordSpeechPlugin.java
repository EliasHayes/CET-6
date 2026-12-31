package com.cet6.study;

import android.speech.tts.TextToSpeech;

import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;

import java.util.Locale;

/**
 * 单词发音的离线回退：使用 Android 系统 TextToSpeech（en-US）。
 * 网页层优先播放在线真人词典发音，网络不可用时才调用这里。
 */
@CapacitorPlugin(name = "WordSpeech")
public class WordSpeechPlugin extends Plugin {
    private TextToSpeech tts;
    private volatile boolean ready = false;

    @Override
    public void load() {
        try {
            tts = new TextToSpeech(getContext(), new TextToSpeech.OnInitListener() {
                @Override
                public void onInit(int status) {
                    if (status == TextToSpeech.SUCCESS && tts != null) {
                        int res = tts.setLanguage(Locale.US);
                        ready = res != TextToSpeech.LANG_MISSING_DATA && res != TextToSpeech.LANG_NOT_SUPPORTED;
                        tts.setSpeechRate(0.9f);
                    }
                }
            });
        } catch (Exception e) {
            ready = false;
        }
    }

    @PluginMethod
    public void speak(PluginCall call) {
        String text = call.getString("text", "");
        if (text == null || text.trim().isEmpty()) {
            call.reject("缺少朗读文本");
            return;
        }
        if (tts == null || !ready) {
            call.reject("系统语音未就绪");
            return;
        }
        try {
            tts.speak(text.trim(), TextToSpeech.QUEUE_FLUSH, null, "cet6-word");
            call.resolve();
        } catch (Exception e) {
            call.reject("朗读失败：" + e.getMessage());
        }
    }

    @Override
    protected void handleOnDestroy() {
        if (tts != null) {
            try {
                tts.stop();
                tts.shutdown();
            } catch (Exception e) {
                // ignore
            }
            tts = null;
        }
        ready = false;
        super.handleOnDestroy();
    }
}
