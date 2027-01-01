package family.gate;

import android.app.*;
import android.content.*;
import android.os.*;
import android.speech.*;
import android.speech.tts.TextToSpeech;
import android.view.*;
import android.widget.*;
import java.util.*;
import java.time.LocalDate;
import java.security.SecureRandom;

public class Main extends Activity {
    final String[] lines={
        "How are you today?|你今天好吗？","I am ready for school.|我准备好上学了。","Can I sit here?|我可以坐这里吗？",
        "May I borrow your pencil?|能借一下你的铅笔吗？","What do you like to do?|你喜欢做什么？","I like reading books.|我喜欢读书。",
        "I play soccer after school.|我放学后踢足球。","Can you say that again?|你能再说一遍吗？","Please speak more slowly.|请说慢一点。",
        "What time is it?|现在几点了？","Where is the library?|图书馆在哪里？","Can you help me please?|请帮我一下好吗？",
        "What would you like for lunch?|午饭你想吃什么？","I would like some chicken.|我想吃点鸡肉。","Can I have some water?|能给我一点水吗？",
        "How much is this book?|这本书多少钱？","I like the blue one.|我喜欢蓝色的那个。","Thank you for your help.|谢谢你的帮助。",
        "It is sunny today.|今天阳光很好。","Let us go to the park.|我们去公园吧。","Would you like to play with me?|你想和我一起玩吗？",
        "I can ride a bike.|我会骑自行车。","We are going home now.|我们现在要回家了。","See you tomorrow morning.|明早见。"
    };
    SharedPreferences prefs;
    LinearLayout box;
    TextView status,phrase,hint,network;
    ProgressBar bar;
    Button speak;
    TextToSpeech voice;
    boolean ready,active;
    SpeechRecognizer mic;
    Remote server;
    Handler ui=new Handler(Looper.getMainLooper());
    String day,mode;
    int index;
    long ms;
    String today(){return LocalDate.now().toString();}
    String target(){return lines[index].split("[|]")[0];}
    TextView label(int size,String value){
        TextView t=new TextView(this);t.setTextSize(size);t.setTextColor(0xff133e3d);
        t.setGravity(Gravity.CENTER);t.setPadding(8,18,8,18);t.setText(value);box.addView(t,-1,-2);return t;
    }
    Button action(String title, Runnable run){
        Button b=new Button(this);b.setText(title);b.setTextSize(17);
        b.setOnClickListener(v->run.run());box.addView(b,-1,-2);return b;
    }
    public void onCreate(Bundle saved){
        super.onCreate(saved);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        prefs=getSharedPreferences("study",0);
        ScrollView scroll=new ScrollView(this);
        box=new LinearLayout(this);box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(40,48,40,48);box.setBackgroundColor(0xffedf5f2);
        scroll.addView(box);setContentView(scroll);
        label(20,"英语解锁   /   每日跟读");
        status=label(23,"");
        bar=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        bar.setMax((int)Practice.GOAL);box.addView(bar,-1,-2);
        phrase=label(27,"");
        hint=label(16,"听一遍，再点朗读。系统语音服务可能联网处理声音。");
        action("听慢速示范",()->{
            if(mic!=null)return;
            if(!ready || voice.speak(target(),TextToSpeech.QUEUE_FLUSH,null,"example")==TextToSpeech.ERROR)
                hint.setText("请在系统语音合成设置中安装美式英语语音包。");
        });
        speak=action("开始朗读",this::listen);
        speak.setBackgroundColor(0xff086a5e);speak.setTextColor(-1);
        action("换一句",()->{if(mic==null){next();render();hint.setText("换句不增加时间。");}});
        action("固定学习页（需要系统确认）",()->{
            if(Practice.release(ms,mode)){hint.setText("今天已放行。");return;}
            try{startLockTask();}catch(Exception e){hint.setText("系统不支持固定，请检查设置。");}
        });
        network=label(15,"");
        action("家长配对 / 更换密钥",()->{
            KeyguardManager kg=getSystemService(KeyguardManager.class);
            Intent i=kg.createConfirmDeviceCredentialIntent("家长验证","请使用家长保管的平板锁屏凭据");
            if(i!=null)startActivityForResult(i,72);
            else hint.setText("请先设置仅家长知道的平板锁屏密码。");
        });
        label(14,"固定前请确认懂得系统取消固定手势，并保管好锁屏密码。家长端仅在此页前台可用。");
        voice=new TextToSpeech(this,code->ui.post(()->{
            if(!isDestroyed() && code==TextToSpeech.SUCCESS && voice!=null){
                ready=voice.setLanguage(Locale.US)>=0;voice.setSpeechRate(.75f);
            }
        }));
    }
    void next(){index=(index+1)%lines.length;prefs.edit().putInt("index",index).apply();}
    void save(){prefs.edit().putString("date",day).putLong("ms",ms).putString("mode",mode).apply();}
    void sync(){
        String d=today();
        if(d.equals(day))return;
        cancel();day=d;
        boolean same=d.equals(prefs.getString("date",""));
        ms=same?prefs.getLong("ms",0):0;mode=same?prefs.getString("mode","auto"):"auto";
        index=prefs.getInt("index",0)%lines.length;save();
    }
    boolean pinned(){return getSystemService(ActivityManager.class).getLockTaskModeState()!=ActivityManager.LOCK_TASK_MODE_NONE;}
    void render(){
        if(active && pinned() && Practice.release(ms,mode)){
            try{stopLockTask();}catch(Exception e){hint.setText("请由家长用系统手势取消固定。");}
        }
        status.setText(String.format(Locale.US,"%02d:%02d / 30:00   ·   ",ms/60000,ms/1000%60)
            +(pinned()?"已固定":"未固定")+(mode.equals("hold")?" · 家长保持":mode.equals("open")?" · 已放行":ms>=Practice.GOAL?" · 达标":""));
        bar.setProgress((int)ms);
        phrase.setText(lines[index].replace('|','\n'));
        speak.setEnabled(mic==null);
        network.setText(server==null?"家长端未连接监听 · 请开启 Tailscale 并配对":"家长端地址  http://"+server.ip+":8765");
    }
    String command(Remote src,String cmd){
        if(!active || src!=server)return null;
        sync();
        if(!cmd.equals("status")){mode=cmd;save();}
        render();
        return "{\"ms\":"+ms+",\"mode\":\""+mode+"\",\"pin\":"+pinned()+"}";
    }
    protected void onActivityResult(int req,int result,Intent data){
        super.onActivityResult(req,result,data);
        if(req!=72 || result!=RESULT_OK)return;
        byte[] random=new byte[16];new SecureRandom().nextBytes(random);
        String key=android.util.Base64.encodeToString(random,11);
        closeServer();prefs.edit().putString("secret",key).apply();
        AlertDialog dialog=new AlertDialog.Builder(this).setTitle("仅家长保存 · 旧密钥已失效")
            .setMessage("请在 iPhone 上记录密钥，注意大小写。\n\n"+key+"\n\n两端连接同一 Tailscale 私网后，用 Safari 打开学习页显示的地址。")
            .setPositiveButton("已保存",null).create();
        dialog.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);dialog.show();
    }
    void closeServer(){
        Remote old=server;server=null;
        if(old!=null)new Thread(old::stop).start();
    }
    final Runnable tick=new Runnable(){public void run(){
        if(!active)return;
        sync();
        try{
            String ip=Remote.vpn(Main.this);
            if(server!=null && !server.ip.equals(ip))closeServer();
            if(server==null && ip!=null && prefs.contains("secret")){
                Remote r=new Remote(Main.this,ip,prefs.getString("secret",""));
                r.start(5000,true);server=r;
            }
        }catch(Exception e){closeServer();}
        render();ui.postDelayed(this,2000);
    }};
    protected void onResume(){super.onResume();active=true;tick.run();}
    protected void onPause(){
        active=false;ui.removeCallbacks(tick);cancel();closeServer();
        if(voice!=null)voice.stop();super.onPause();
    }
    protected void onDestroy(){if(voice!=null)voice.shutdown();super.onDestroy();}
    void cancel(){
        SpeechRecognizer old=mic;mic=null;
        if(old!=null){old.cancel();old.destroy();hint.setText("本次已暂停。");}
    }
    void listen(){
        sync();
        if(!active || mic!=null || voice!=null && voice.isSpeaking())return;
        if(checkSelfPermission(android.Manifest.permission.RECORD_AUDIO)!=0){
            requestPermissions(new String[]{android.Manifest.permission.RECORD_AUDIO},4);
            hint.setText("授权后再点开始朗读。");return;
        }
        if(!SpeechRecognizer.isRecognitionAvailable(this)){
            hint.setText("系统缺少语音识别服务，需安装支持英语的识别引擎。");return;
        }
        try{
            SpeechRecognizer current=SpeechRecognizer.createSpeechRecognizer(this);
            mic=current;
            String date=day,expected=target();
            current.setRecognitionListener(new RecognitionListener(){
                long start=-1,end=-1;
                public void onBeginningOfSpeech(){if(start<0)start=SystemClock.elapsedRealtime();}
                public void onEndOfSpeech(){if(end<0)end=SystemClock.elapsedRealtime();}
                public void onReadyForSpeech(Bundle b){if(mic==current)hint.setText("请开始读英文。");}
                public void onRmsChanged(float v){}
                public void onBufferReceived(byte[] b){}
                public void onPartialResults(Bundle b){}
                public void onEvent(int n,Bundle b){}
                public void onError(int code){
                    if(mic!=current)return;
                    cancel();hint.setText("没有识别成功，请重试。错误码 "+code);render();
                }
                public void onResults(Bundle b){
                    if(mic!=current || !active)return;
                    ArrayList<String> list=b.getStringArrayList(SpeechRecognizer.RESULTS_RECOGNITION);
                    String heard=list==null || list.isEmpty()?"":list.get(0);
                    long gain=Practice.credit(expected,heard,start,end,date.equals(today()));
                    cancel();sync();
                    if(gain>0 && date.equals(day)){
                        long before=ms;ms=Math.min(Practice.GOAL,ms+gain);next();save();
                        hint.setText(String.format(Locale.US,"读对了！本次累计 %.1f 秒",(ms-before)/1000.0));
                    }else hint.setText("听到 “"+heard+"” 。请完整再读一次，本次未计时。");
                    render();
                }
            });
            Intent i=new Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH);
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE,"en-US");
            i.putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL,RecognizerIntent.LANGUAGE_MODEL_FREE_FORM);
            i.putExtra(RecognizerIntent.EXTRA_PREFER_OFFLINE,true);
            hint.setText("正在准备麦克风…");render();current.startListening(i);
            ui.postDelayed(()->{if(mic==current){cancel();hint.setText("超时了，请重试。");render();}},20000);
        }catch(Exception e){cancel();hint.setText("请检查语音服务和麦克风权限。");render();}
    }
}
