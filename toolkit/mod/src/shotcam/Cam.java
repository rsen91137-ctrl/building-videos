package shotcam;
import net.minecraft.client.*;import net.minecraft.client.player.LocalPlayer;
import java.nio.file.*;import java.util.*;
public class Cam{
  static final Path DIR=Path.of(System.getProperty("shotcam.dir"));
  static final ArrayDeque<String> q=new ArrayDeque<>();
  static String[] cur;static int frames;static long t0;static double x,y,z;static float yaw,pitch;static String scr="";static int scT;static boolean active,init,saving;static int fov=70;static long last;
  static void log(String s){System.out.println("[shotcam] "+s);try{Files.writeString(DIR.resolve("log.txt"),s+"\n",StandardOpenOption.CREATE,StandardOpenOption.APPEND);}catch(Exception e){}}
  static void cmd(Minecraft m,String c){var s=m.getSingleplayerServer();if(s!=null)s.execute(()->s.getCommands().performPrefixedCommand(s.createCommandSourceStack(),c));}
  static boolean terrainDone(){try{Class<?> c=Class.forName("net.caffeinemc.mods.sodium.client.render.SodiumWorldRenderer");Object i=c.getMethod("instanceNullable").invoke(null);return i!=null&&(Boolean)c.getMethod("isTerrainRenderComplete").invoke(i);}catch(Throwable t){return true;}}
  static void pack(String n)throws Exception{Class<?> I=Class.forName("net.irisshaders.iris.Iris");Object cfg=I.getMethod("getIrisConfig").invoke(null);
    if(n.equals("off"))cfg.getClass().getMethod("setShadersEnabled",boolean.class).invoke(cfg,false);
    else{cfg.getClass().getMethod("setShadersEnabled",boolean.class).invoke(cfg,true);cfg.getClass().getMethod("setShaderPackName",String.class).invoke(cfg,n);}
    cfg.getClass().getMethod("save").invoke(cfg);I.getMethod("reload").invoke(null);}
  public static void place(){Minecraft m=Minecraft.getInstance();LocalPlayer p=m.player;if(!active||p==null)return;
    double ey=y-p.getEyeHeight();p.setPos(x,ey,z);p.xo=x;p.yo=ey;p.zo=z;p.xOld=x;p.yOld=ey;p.zOld=z;p.setYRot(yaw);p.setXRot(pitch);p.yRotO=yaw;p.xRotO=pitch;p.setYHeadRot(yaw);p.yHeadRotO=yaw;p.setDeltaMovement(0,0,0);}
  // ---- deterministic recording
  public static volatile boolean rec;static double fps=24;static long fakeMs,fakeNs;static int idx,total,warm,pend;static String rn;static double[][] keys;static java.util.concurrent.atomic.AtomicInteger out=new java.util.concurrent.atomic.AtomicInteger();
  static final java.util.concurrent.ExecutorService io=java.util.concurrent.Executors.newFixedThreadPool(2,r->{Thread th=new Thread(r);th.setDaemon(true);return th;});
  public static long ms(long real){if(!rec){fakeMs=real;return real;}return fakeMs;}
  public static long ns(long real){if(!rec){fakeNs=real;return real;}return fakeNs;}
  static double ease(double a){return a*a*a*(a*(a*6-15)+10);}
  static void pose(double t){int n=keys.length;if(n==1){set(keys[0]);return;}double T=keys[n-1][0],u=t/T;u=(double)Math.max(0,Math.min(1,u));u=easeAll&&n<=4?ease(u)*.6+u*.4:u;t=u*T;int i=0;while(i<n-2&&t>keys[i+1][0])i++;double a=(t-keys[i][0])/(keys[i+1][0]-keys[i][0]);double[] p0=keys[Math.max(0,i-1)],p1=keys[i],p2=keys[i+1],p3=keys[Math.min(n-1,i+2)],r=new double[p1.length];
    for(int k=1;k<r.length;k++){double m1=(p2[k]-p0[k])*.5,m2=(p3[k]-p1[k])*.5,a2=a*a,a3=a2*a;if(i==0)m1=p2[k]-p1[k];if(i==n-2)m2=p2[k]-p1[k];r[k]=(2*a3-3*a2+1)*p1[k]+(a3-2*a2+a)*m1+(-2*a3+3*a2)*p2[k]+(a3-a2)*m2;}set(r);}
  static boolean easeAll=true;
  static void set(double[] r){x=r[1];y=r[2];z=r[3];yaw=(float)r[4];pitch=(float)r[5];fovX=r.length>6?(float)r[6]:0;if(r.length>7)Minecraft.getInstance().options.gamma().set(Math.min(1,Math.sqrt(Math.max(0,r[7])/200)));}
  // fractional field of view for dolly zooms, read by the Camera mixin; 0 = use the option
  static float fovX;public static float fov(float v){return active&&fovX>0?fovX:v;}
  // ---- build replay (client side only, never written to the save)
  record B(net.minecraft.core.BlockPos p,net.minecraft.world.level.block.state.BlockState s,net.minecraft.world.level.block.entity.BlockEntity e,int stage,double key){}
  static List<B> build=List.of();static int placed;static double b0,b1;
  static final Set<String> NAT=Set.of("stone","sandstone","tuff","diorite","andesite","granite","sand","bedrock","deepslate","water","gravel","dirt","lava","smooth_basalt","calcite","bubble_column","kelp","kelp_plant","seagrass","tall_seagrass","coal_ore","iron_ore","copper_ore","gold_ore","redstone_ore","lapis_ore","diamond_ore","obsidian","tinted_glass","magma_block","clay");
  static int stage(String n){if(n.equals("light")||n.contains("torch")||n.contains("candle")||n.contains("lantern")||n.contains("end_rod")||n.contains("bulb")||n.equals("fire")||n.contains("campfire")||n.contains("glowstone")||n.contains("froglight"))return 3;
    if(n.contains("potted")||n.contains("pot")||n.contains("coral")||n.contains("bush")||n.contains("leaves")||n.contains("button")||n.contains("banner")||n.contains("carpet")||n.contains("sign")||n.contains("shelf")||n.contains("vines")||n.contains("egg")||n.contains("bamboo")||n.contains("lichen")||n.contains("chain")||n.contains("bluet"))return 2;
    if(n.startsWith("sandstone")||n.startsWith("smooth_sandstone")||n.startsWith("stone")||n.startsWith("andesite")||n.startsWith("granite")||n.startsWith("diorite")||n.startsWith("tuff")||n.contains("cobble")||n.contains("brick")||n.contains("prismarine"))return 0;return 1;}
  static void loadBuild(Minecraft m,int[] b,double from,double to,String order){var L=new ArrayList<B>();var lv=m.level;double cx=(b[0]+b[1])/2.,cz=(b[4]+b[5])/2.;var rnd=new Random(7);
    for(int Y=b[2];Y<=b[3];Y++)for(int Z=b[4];Z<=b[5];Z++)for(int X=b[0];X<=b[1];X++){var p=new net.minecraft.core.BlockPos(X,Y,Z);var s=lv.getBlockState(p);if(s.isAir())continue;String n=net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();if(NAT.contains(n))continue;int st=stage(n);double k=st==0?(Y-b[2])*1.0:st==1?(Math.atan2(Z-cz,X-cx)+Math.PI)*3+(Y-b[2])*.4:rnd.nextDouble()*10;if(!order.isEmpty()){k=Math.sqrt((X+.5-x)*(X+.5-x)+(Y+.5-y)*(Y+.5-y)+(Z+.5-z)*(Z+.5-z));if(order.equals("far"))k=-k;}L.add(new B(p,s,lv.getBlockEntity(p),st,k+rnd.nextDouble()));}
    L.sort(Comparator.comparingInt(B::stage).thenComparingDouble(B::key));build=L;placed=0;b0=from;b1=to;int[] c=new int[4];for(B q:L)c[q.stage]++;
    var air=net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();for(int i=L.size()-1;i>=0;i--)lv.setBlock(L.get(i).p,air,2|16|32,0);log("build "+L.size()+" stages "+Arrays.toString(c));}
  static void advance(Minecraft m,double t){if(build.isEmpty())return;double a=(t-b0)/(b1-b0);a=Math.max(0,Math.min(1,a));int[] c=new int[4];for(B q:build)c[q.stage]++;double[] w={.30,.36,.20,.14};double acc=0;int want=0;for(int s=0;s<4;s++){double f=Math.max(0,Math.min(1,(a-acc)/w[s]));want+=(int)Math.round(f*c[s]);acc+=w[s];}
    while(placed<want){B q=build.get(placed++);m.level.setBlock(q.p,q.s,2|16|32,0);if(q.e!=null){q.e.clearRemoved();m.level.setBlockEntity(q.e);}}}
  static void recStep(Minecraft m){
    if(warm>0){if(--warm==0||warm>0&&!terrainDone()&&warm<3)warm=terrainDone()?0:3;fakeMs+=(long)(1000/fps);fakeNs+=(long)(1e9/fps);return;}
    if(!terrainDone()&&pend<12){pend++;return;} // wait for meshes, clock frozen
    pend=0;final int i=idx;final String n=rn;
    sent++;Screenshot.takeScreenshot(m.gameRenderer.mainRenderTarget(),img->io.execute(()->{try{img.writeToFile(DIR.resolve(n).resolve(String.format("%05d.png",i)));}catch(Exception e){log("ERR "+e);}finally{img.close();out.incrementAndGet();}}));
    idx++;if(idx>=total){rec=false;build=List.of();Actor.clear(m);Puppet.clear(m);Puppet.frames.clear();log(String.format("recorded %s %d frames in %.0fs",n,total,(System.nanoTime()-t0)/1e9));cur=null;return;}
    fakeMs=(long)(baseMs+idx*1000./fps);fakeNs=(long)(baseNs+idx*1e9/fps);double t=idx/fps;pose(t);advance(m,t);Actor.apply(m,t,1/fps);Puppet.apply(m,idx,1/fps);}
  static double baseMs,baseNs;static int sent;
  // a beacon looks at its base only when game time % 80 == 0 ; with one picture a second the client can miss that for minutes and the beam never shows. So ask for it here, with the game's own check
  static void beacons(Minecraft m){try{var c=net.minecraft.world.level.block.entity.BeaconBlockEntity.class;var f=c.getDeclaredField("levels");f.setAccessible(true);var u=c.getDeclaredMethod("updateBase",net.minecraft.world.level.Level.class,int.class,int.class,int.class);u.setAccessible(true);
    int cx=(int)Math.floor(x)>>4,cz=(int)Math.floor(z)>>4,r=m.options.renderDistance().get();for(int i=-r;i<=r;i++)for(int j=-r;j<=r;j++){var ch=m.level.getChunkSource().getChunkNow(cx+i,cz+j);if(ch==null)continue;
      for(var e:ch.getBlockEntities().values())if(c.isInstance(e)&&f.getInt(e)==0){var p=e.getBlockPos();int n=(Integer)u.invoke(null,m.level,p.getX(),p.getY(),p.getZ());if(n>0){f.setInt(e,n);log("beacon "+p.toShortString()+" levels "+n);}}}}catch(Throwable t){log("ERR beacons "+t);}}
  public static void frame(){try{step();}catch(Throwable t){t.printStackTrace();log("ERR "+t);cur=null;}}
  static void step()throws Exception{
    Minecraft m=Minecraft.getInstance();
    if(m.level==null||m.player==null){var sc=m.gui.screen();String n=sc==null?"none":sc.getClass().getSimpleName();if(!n.equals(scr)){scr=n;log("screen "+n);scT=0;}
      if(sc!=null&&++scT==20){for(var c:sc.children())if(c instanceof net.minecraft.client.gui.components.Button b){log("  button "+b.getMessage().getString());}
        if(n.contains("Confirm")||n.contains("Backup")||n.contains("Warning")||n.contains("Notice")||n.contains("Alert"))for(var c:sc.children())if(c instanceof net.minecraft.client.gui.components.Button b){String s=b.getMessage().getString();if(s.matches("(?i).*(know what|proceed|yes|continue|skip|load anyway).*")){log("  click "+s);var ev=new net.minecraft.client.input.KeyEvent(257,0,0);b.onPress(ev);break;}}}
      return;}
    if(!init){init=true;if(!m.gui.hud.isHidden())m.gui.hud.toggle();cmd(m,"gamemode spectator @a");cmd(m,"gamerule advance_time false");cmd(m,"gamerule advance_weather false");cmd(m,"gamerule spawn_mobs false");cmd(m,"weather clear");log("ready");}
    if(m.gui.screen()!=null)m.gui.setScreen(null);
    place();
    if(saving)return;
    if(!rec&&cur!=null&&frames%8==7)beacons(m);
    if(rec){if(idx==0&&warm==1){baseMs=fakeMs;baseNs=fakeNs;}recStep(m);if(warm==0&&idx==0){baseMs=fakeMs;baseNs=fakeNs;}return;}
    if(cur==null){
      Path f=DIR.resolve("cmd.txt");
      if(q.isEmpty()&&Files.exists(f)){q.addAll(Files.readAllLines(f));Files.delete(f);}
      String l=q.poll();if(l==null||l.isBlank())return;cur=l.trim().split("\t");frames=0;t0=System.nanoTime();
      switch(cur[0]){
        case "pack":pack(cur[1]);log("pack "+cur[1]);cur=null;return;
        case "cmd":cmd(m,cur[1]);cur=null;return;
        case "rd":m.options.renderDistance().set(Integer.parseInt(cur[1]));cur=null;return;
        case "quit":if(out.get()<sent){q.addFirst(l);cur=null;return;}m.stop();return;     // not before the last picture is written
        case "shot":fovX=0;x=Double.parseDouble(cur[2]);y=Double.parseDouble(cur[3]);z=Double.parseDouble(cur[4]);yaw=Float.parseFloat(cur[5]);pitch=Float.parseFloat(cur[6]);m.options.fov().set(Integer.parseInt(cur[7]));active=true;cmd(m,"time set "+cur[9]);cmd(m,"tp @a "+x+" "+(y-1.62)+" "+z);return;
        case "box":{int[] b=new int[6];for(int i=0;i<6;i++)b[i]=Integer.parseInt(cur[1+i]);loadBuild(m,b,Double.parseDouble(cur[7]),Double.parseDouble(cur[8]),cur.length>9?cur[9]:"");cur=null;return;}
        case "cut":{int[] b=new int[6];for(int i=0;i<6;i++)b[i]=Integer.parseInt(cur[1+i]);int c=0;var air=net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();for(int Y=b[3];Y>=b[2];Y--)for(int Z=b[4];Z<=b[5];Z++)for(int X=b[0];X<=b[1];X++){var p=new net.minecraft.core.BlockPos(X,Y,Z);if(!m.level.getBlockState(p).isAir()){m.level.setBlock(p,air,2|16|32,0);c++;}}log("cut "+c);cur=null;return;}
        case "actor":{int[] b=new int[6];for(int i=0;i<6;i++)b[i]=Integer.parseInt(cur[1+i]);Actor.loadSkin(DIR.resolve(cur[9]).toString(),cur.length>10&&cur[10].equals("slim"));{String[] e=Files.readAllLines(DIR.resolve(cur[11]+".key")).stream().filter(q->!q.isBlank()).reduce((q,w)->w).get().trim().split("\\s+");Actor.cam2=new net.minecraft.world.phys.Vec3(Double.parseDouble(e[1]),Double.parseDouble(e[2]),Double.parseDouble(e[3]));Actor.yaw2=Double.parseDouble(e[4]);}Actor.setup(m,b,Double.parseDouble(cur[7]),Double.parseDouble(cur[8]),new net.minecraft.world.phys.Vec3(x,y,z),yaw);cur=null;return;}
        case "pup":if(cur[1].equals("off")){Puppet.clear(m);Puppet.frames.clear();}else{Puppet.load(m,DIR.resolve(cur[1]+".pup"));if(cur.length>2)Puppet.apply(m,Integer.parseInt(cur[2]),1/30.);}cur=null;return;
        case "path":{rn=cur[1];fps=Double.parseDouble(cur[2]);total=Integer.parseInt(cur[3]);warm=Integer.parseInt(cur[4]);m.options.fov().set(Integer.parseInt(cur[5]));cmd(m,"time set "+cur[6]);Files.createDirectories(DIR.resolve(rn));
          keys=Files.readAllLines(DIR.resolve(rn+".key")).stream().filter(s->!s.isBlank()).map(s->Arrays.stream(s.trim().split("\\s+")).mapToDouble(Double::parseDouble).toArray()).toArray(double[][]::new);pose(0);active=true;cmd(m,"tp @a "+x+" "+(y-1.62)+" "+z);idx=0;pend=0;rec=true;return;}
        default:log("? "+l);cur=null;return;}
    }
    frames++;double el=(System.nanoTime()-t0)/1e9;
    if(frames>=Integer.parseInt(cur[8])&&el>4&&(terrainDone()||el>90)){
      String n=cur[1];saving=true;int fr=frames;
      Screenshot.takeScreenshot(m.gameRenderer.mainRenderTarget(),img->{try{img.writeToFile(DIR.resolve(n+".png"));log(String.format("saved %s %dx%d frames=%d %.1fs terrain=%b",n,img.getWidth(),img.getHeight(),fr,el,terrainDone()));}catch(Exception e){log("ERR "+e);}finally{img.close();saving=false;cur=null;}});
    }
  }
}
