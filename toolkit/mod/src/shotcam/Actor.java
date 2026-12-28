package shotcam;
import net.minecraft.client.Minecraft;import net.minecraft.client.multiplayer.ClientLevel;import net.minecraft.client.player.RemotePlayer;
import net.minecraft.world.entity.player.*;import net.minecraft.core.*;import net.minecraft.world.level.block.state.BlockState;import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.resources.Identifier;import net.minecraft.world.phys.Vec3;import java.util.*;import java.nio.file.*;
/** Stand-in player that walks through a room and places blocks. Client side only. */
public class Actor extends RemotePlayer{
  static PlayerSkin skin;float swing;
  Actor(ClientLevel l){super(l,new com.mojang.authlib.GameProfile(UUID.fromString("00000000-0000-4000-8000-000000000777"),"Friend"));setId(-777);}
  @Override public void tick(){} @Override public void aiStep(){}
  @Override public PlayerSkin getSkin(){return skin;}
  @Override public float getSwingAnimation(float p){return swing;}
  static void loadSkin(String f,boolean slim)throws Exception{var id=Identifier.fromNamespaceAndPath("shotcam","friend");
    try(var in=Files.newInputStream(Path.of(f))){var img=com.mojang.blaze3d.platform.NativeImage.read(in);Minecraft.getInstance().getTextureManager().register(id,new net.minecraft.client.renderer.texture.DynamicTexture(()->"friend",img));}
    skin=PlayerSkin.insecure(new ClientAsset.ResourceTexture(id,id),null,null,slim?PlayerModelType.SLIM:PlayerModelType.WIDE);}
  static boolean inView(Vec3 c,Vec3 cam,double fx,double fz){double h=Math.hypot(c.x-cam.x,c.z-cam.z);return h>2&&((c.x-cam.x)*fx+(c.z-cam.z)*fz)/h>.885;}
  record Q(BlockPos p,BlockState s,BlockEntity e,int st){}
  static class G{List<Q> q=new ArrayList<>();double t0,t1;Vec3 at,look;int st;Vec3 c(){double x=0,y=0,z=0;for(Q b:q){x+=b.p.getX()+.5;y+=b.p.getY()+.5;z+=b.p.getZ()+.5;}int n=q.size();return new Vec3(x/n,y/n,z/n);}}
  static List<G> gs=List.of();static int gi,qi;static Actor a;static Vec3 prev;static double yawS;static float walk;
  static boolean open(ClientLevel l,double x,double y,double z){var p=BlockPos.containing(x,y,z);return l.getBlockState(p).getCollisionShape(l,p).isEmpty();}
  static boolean sees(ClientLevel l,Vec3 c,Vec3 t){Vec3 d=t.subtract(c);int n=(int)(d.length()*3);for(int i=1;i<n;i++){Vec3 q=c.add(d.scale(i/(double)n));var p=BlockPos.containing(q.x,q.y,q.z);if(l.getBlockState(p).isSolidRender())return false;}return true;}
  static void setup(Minecraft m,int[] b,double from,double to,Vec3 cam,float camYaw){var l=m.level;double fx=-Math.sin(Math.toRadians(camYaw)),fz=Math.cos(Math.toRadians(camYaw));
    List<Q> all=new ArrayList<>();for(int Y=b[2];Y<=b[3];Y++)for(int Z=b[4];Z<=b[5];Z++)for(int X=b[0];X<=b[1];X++){var p=new BlockPos(X,Y,Z);var s=l.getBlockState(p);if(s.isAir())continue;String k=BuiltIn(s);if(Cam.NAT.contains(k)||k.equals("light"))continue;all.add(new Q(p,s,l.getBlockEntity(p),Cam.stage(k)));}
    int max=(int)((to-from)/.45),cell=3;List<G> near;List<Q> far;
    do{Map<String,G> M=new LinkedHashMap<>();for(Q q:all){String key=q.st+":"+Math.floorDiv(q.p.getX(),cell)+":"+Math.floorDiv(q.p.getZ(),cell);G g=M.computeIfAbsent(key,z->new G());g.st=q.st;g.q.add(q);}
      near=new ArrayList<>();far=new ArrayList<>();for(G g:M.values()){Vec3 c=g.c();if(c.distanceTo(cam)<=14&&inView(c,cam,fx,fz))near.add(g);else far.addAll(g.q);}cell++;}while(near.size()>max&&cell<24);
    double[] w={.13,.44,.24,.19};List<G> out=new ArrayList<>();var rnd=new Random(5);Vec3 at=cam;double t=from,tw=0;int[] cnt=new int[4];for(G g:near)cnt[g.st]+=g.q.size()+8;for(int i=0;i<4;i++)if(cnt[i]>0)tw+=w[i];
    for(int st=0;st<4;st++){final int S=st;var L=new ArrayList<G>();for(G g:near)if(g.st==st)L.add(g);var F=new ArrayList<Q>();for(Q q:far)if(q.st==st)F.add(q);F.sort(Comparator.comparingDouble(q->q.p.getY()*.6+q.p.getX()*.25+Math.floorMod(q.p.hashCode()*31,3)));
      if(L.isEmpty()){if(!F.isEmpty()&&!out.isEmpty())out.get(out.size()-1).q.addAll(F);else if(!F.isEmpty()){for(Q q:far)if(q.st==S)q.toString();G g=new G();g.st=st;g.q=F;g.t0=g.t1=t;g.look=cam;out.add(g);}continue;}
      int fi=0,left=cnt[st];while(!L.isEmpty()){G best=null;double bd=1e9;for(G g:L){double d=g.c().distanceTo(at);if(d<bd){bd=d;best=g;}}L.remove(best);G g=best;Vec3 c=g.c();g.look=at=c;int me=g.q.size()+8;double d=(to-from)*w[st]/tw*me/cnt[st];g.t0=t;g.t1=t+=d;
        g.q.sort(Comparator.comparingInt((Q q)->q.p.getY()).thenComparingInt(q->q.p.hashCode()%97));int take=L.isEmpty()?F.size()-fi:(int)Math.round((F.size()-fi)*(double)me/left);left-=me;
        List<Q> mix=new ArrayList<>();int a=0,z=0,na=g.q.size();while(a<na||z<take){if(z>=take||a<na&&(double)a/na<=(double)z/Math.max(1,take))mix.add(g.q.get(a++));else{mix.add(F.get(fi+z));z++;}}fi+=take;g.q=mix;out.add(g);}}
    Vec3 last=null;for(G g:out){if(g.t1<=g.t0){g.at=last;continue;}Vec3 c=g.look;double bs=-1e9;
      for(int i=0;i<1500;i++){double an=rnd.nextDouble()*Math.PI*2,r=1.8+rnd.nextDouble()*4.5;double x=Math.floor(c.x+Math.cos(an)*r)+.5,z=Math.floor(c.z+Math.sin(an)*r)+.5;
        for(double y=Math.floor(c.y)+1;y>c.y-9&&y>=b[2];y--){if(!open(l,x,y,z)||!open(l,x,y+1,z)||open(l,x,y-1,z))continue;
          double ry=c.y-y>4.2?Math.min(Math.floor(c.y-2.6),Math.floor(cam.y)):y;if(ry!=y&&!(open(l,x,ry,z)&&open(l,x,ry+1,z)))continue;Vec3 f=new Vec3(x,ry,z);
          double dc=f.distanceTo(cam);double ahead=((x-cam.x)*fx+(z-cam.z)*fz)/Math.max(.1,Math.hypot(x-cam.x,z-cam.z));Vec3 toW=c.subtract(f).multiply(1,0,1).normalize(),toC=cam.subtract(f).multiply(1,0,1).normalize();
          double va=Math.toDegrees(Math.atan2(ry+1.5-cam.y,Math.hypot(x-cam.x,z-cam.z)));double sc=(va>-20&&va<17?5:0)+(sees(l,cam,f.add(0,1.5,0))?4:0)+(ahead>.915?4:ahead)-Math.abs(dc-6.2)*.7+(dc<5?-6:0)-toW.dot(toC)*2.5;if(sc>bs){bs=sc;g.at=f;}break;}}
      if(g.at==null)g.at=last!=null?last:new Vec3(c.x,b[2]+3,c.z);last=g.at;}
    {G e=new G();e.st=3;e.t0=to;e.t1=to+60;double bs=-1e9;for(int i=0;i<4000;i++){double x=Math.floor(cam.x+(rnd.nextDouble()-.5)*18)+.5,z=Math.floor(cam.z+(rnd.nextDouble()-.5)*18)+.5;for(double y=Math.floor(cam.y)+1;y>cam.y-6;y--){if(!open(l,x,y,z)||!open(l,x,y+1,z)||open(l,x,y-1,z))continue;Vec3 f=new Vec3(x,y,z);double h=Math.hypot(x-cam.x,z-cam.z),ah=((x-cam.x)*fx+(z-cam.z)*fz)/h;double sc=(sees(l,cam,f.add(0,1.5,0))?4:0)+(sees(l,cam,f.add(0,.4,0))?2:0)+(ah>.925&&ah<.975?4:0)-Math.abs(h-6.5)*.6;if(sc>bs){bs=sc;e.at=f;}break;}}
      if(e.at!=null){Vec3 d=e.at.subtract(cam).multiply(1,0,1).normalize();e.look=e.at.add(d.scale(20)).add(0,1.6,0);out.add(e);}}
    for(G g:out)if(g.at==null)g.at=last;
    var dim=net.minecraft.world.level.block.Blocks.LIGHT.defaultBlockState().setValue(net.minecraft.world.level.block.LightBlock.LEVEL,9);var air=net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
    for(int i=out.size()-1;i>=0;i--)for(int j=out.get(i).q.size()-1;j>=0;j--){Q q=out.get(i).q.get(j);l.setBlock(q.p,q.st==3?dim:air,2|16|32,0);}
    gs=out;gi=qi=0;if(a!=null)l.removeEntity(-777,net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);a=new Actor(l);l.addEntity(a);prev=null;walk=0;apply(m,0,1/24.);
    StringBuilder sb=new StringBuilder();for(G g:out)if(g.t1>g.t0)sb.append(String.format("%d:%.1f@%.1fs ",g.st,g.at.distanceTo(cam),g.t0));Cam.log("dist "+sb);Cam.log("actor "+all.size()+" blocks, "+near.size()+" near groups, "+far.size()+" far blocks");}
  static String BuiltIn(BlockState s){return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();}
  static double sm(double v){v=Math.max(0,Math.min(1,v));return v*v*(3-2*v);}
  static void apply(Minecraft m,double t,double dt){if(gs.isEmpty())return;var l=m.level;
    int k=0;while(k<gs.size()-1&&t>=gs.get(k).t1)k++;G g=gs.get(k);double u=g.t1>g.t0?(t-g.t0)/(g.t1-g.t0):1;
    while(gi<k||gi==k&&qi<(int)Math.ceil(Math.max(0,Math.min(1,(u-.15)/.85))*g.q.size())){G h=gs.get(gi);if(qi<h.q.size()){Q q=h.q.get(qi++);l.setBlock(q.p,q.s,2|16|32,0);if(q.e!=null){q.e.clearRemoved();l.setBlockEntity(q.e);}}if(qi>=h.q.size()&&gi<gs.size()-1){gi++;qi=0;}else if(qi>=h.q.size())break;}
    Vec3 A=k>0?gs.get(k-1).at:g.at,B=g.at;Vec3 p=A.lerp(B,sm(g.q.isEmpty()?(t-g.t0)/.5:u/.4));Vec3 lk=g.look;double dx=lk.x-p.x,dz=lk.z-p.z,dy=lk.y-(p.y+1.6);double yw=Math.toDegrees(Math.atan2(-dx,dz));if(prev==null){yawS=yw;prev=p;}
    double dd=((yw-yawS+540)%360)-180;yawS+=dd*Math.min(1,dt*14);float pt=(float)Math.max(-28,Math.min(28,-Math.toDegrees(Math.atan2(dy,Math.hypot(dx,dz)))));double v=p.subtract(prev).horizontalDistance();prev=p;
    a.setPos(p.x,p.y,p.z);a.xo=a.xOld=p.x;a.yo=a.yOld=p.y;a.zo=a.zOld=p.z;float y=(float)yawS;a.setYRot(y);a.yRotO=y;a.setXRot(pt);a.xRotO=pt;a.yHeadRot=a.yHeadRotO=y;a.yBodyRot=a.yBodyRotO=y;a.tickCount=(int)(t*20);
    a.walkAnimation.update((float)Math.min(1,v*4),.6f,1f);boolean busy=t>=gs.get(0).t0&&!g.q.isEmpty()&&u>.1;a.swing=busy?(float)((t*4.2)%1):0;
    var it=g.q.isEmpty()?net.minecraft.world.item.Items.AIR:g.q.get(Math.min(g.q.size()-1,gi==k?qi:0)).s.getBlock().asItem();a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,new net.minecraft.world.item.ItemStack(it));}
  static void clear(Minecraft m){if(a!=null&&m.level!=null)m.level.removeEntity(-777,net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);a=null;gs=List.of();}
}
