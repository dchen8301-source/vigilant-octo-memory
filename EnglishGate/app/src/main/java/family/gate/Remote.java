package family.gate;
import android.net.*;
import android.content.Context;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.io.*;
import fi.iki.elonen.NanoHTTPD;

final class Remote extends NanoHTTPD {
    final Main app;
    final String ip,html,key;
    static String vpn(Context c){
        ConnectivityManager cm=c.getSystemService(ConnectivityManager.class);
        Network n=cm.getActiveNetwork();
        NetworkCapabilities cap=cm.getNetworkCapabilities(n);
        LinkProperties props=cm.getLinkProperties(n);
        if(cap==null || !cap.hasTransport(NetworkCapabilities.TRANSPORT_VPN) || props==null)return null;
        for(LinkAddress a:props.getLinkAddresses()){
            String s=a.getAddress().getHostAddress();
            if(privateAddress(s))return s;
        }
        return null;
    }
    static boolean privateAddress(String s){
        if(s==null || !s.matches("100[.][0-9]{1,3}[.][0-9]{1,3}[.][0-9]{1,3}"))return false;
        int b=Integer.parseInt(s.split("[.]")[1]);
        return b>=64 && b<=127;
    }
    Remote(Main a,String addr,String secret)throws IOException{
        super(addr,8765);
        app=a;ip=addr;key=secret;
        try(InputStream in=a.getAssets().open("parent.html");java.util.Scanner sc=new java.util.Scanner(in,"UTF-8")){
            html=sc.useDelimiter("\\A").next();
        }
    }
    public Response serve(IHTTPSession s){
        String host=ip+":8765", origin=s.getHeaders().get("origin");
        if(!host.equals(s.getHeaders().get("host")) || !privateAddress(s.getRemoteIpAddress())
            || !ip.equals(vpn(app)) || (origin!=null && !origin.equals("http://"+host)))return deny();
        Response r;
        if(s.getMethod()==Method.GET && "/".equals(s.getUri()))
            r=newFixedLengthResponse(Response.Status.OK,"text/html; charset=utf-8",html);
        else {
            String token=s.getHeaders().get("x-parent");
            if(s.getMethod()!=Method.POST || token==null || !MessageDigest.isEqual(
                key.getBytes(StandardCharsets.UTF_8),token.getBytes(StandardCharsets.UTF_8))
                || !s.getUri().matches("/(status|auto|hold|open)"))return deny();
            java.util.concurrent.FutureTask<String> f=new java.util.concurrent.FutureTask<>(
                () -> app.command(this,s.getUri().substring(1)));
            app.runOnUiThread(f);
            try{
                String out=f.get(3,java.util.concurrent.TimeUnit.SECONDS);
                if(out==null)return deny();
                r=newFixedLengthResponse(Response.Status.OK,"application/json",out);
            }catch(Exception e){f.cancel(false);return deny();}
        }
        r.addHeader("Cache-Control","no-store");
        r.addHeader("X-Frame-Options","DENY");
        r.addHeader("Content-Security-Policy","default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'");
        return r;
    }
    Response deny(){return newFixedLengthResponse(Response.Status.FORBIDDEN,"text/plain","Denied");}
}
