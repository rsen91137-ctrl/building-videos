package shotcam;
import net.minecraft.client.Minecraft;import net.minecraft.client.multiplayer.ClientLevel;import net.minecraft.client.player.RemotePlayer;
import net.minecraft.world.entity.player.*;import net.minecraft.core.*;import net.minecraft.world.level.block.state.BlockState;import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.resources.Identifier;import net.minecraft.world.phys.Vec3;import java.util.*;import java.nio.file.*;
/** Stand-in player that walks through a room and places blocks. Client side only. */
public class Actor extends RemotePlayer{
  static PlayerSkin skin;
  Actor(ClientLevel l){super(l,new com.mojang.authlib.GameProfile(UUID.fromString("00000000-0000-4000-8000-000000000777"),"Friend"));setId(-777);}
  @Override public void tick(){} @Override public void aiStep(){}
  @Override public PlayerSkin getSkin(){return skin;}
  static void loadSkin(String f,boolean slim)throws Exception{var id=Identifier.fromNamespaceAndPath("shotcam","friend");
    try(var in=Files.newInputStream(Path.of(f))){var img=com.mojang.blaze3d.platform.NativeImage.read(in);Minecraft.getInstance().getTextureManager().register(id,new net.minecraft.client.renderer.texture.DynamicTexture(()->"friend",img));}
    skin=PlayerSkin.insecure(new ClientAsset.ResourceTexture(id,id),null,null,slim?PlayerModelType.SLIM:PlayerModelType.WIDE);}
  static boolean inView(Vec3 c,Vec3 cam,double fx,double fz){return ahead(c,cam,fx,fz)>.885&&Math.hypot(c.x-cam.x,c.z-cam.z)>2;}
  static double ahead(Vec3 c,Vec3 cam,double fx,double fz){return ((c.x-cam.x)*fx+(c.z-cam.z)*fz)/Math.max(.1,Math.hypot(c.x-cam.x,c.z-cam.z));}
  /** Degrees off the picture centre, worst of the first and last camera position. */
  static double off(Vec3 f,double yaw1){return Math.max(Math.abs(wrap(yaw(f.x-camP.x,f.z-camP.z)-yaw1)),Math.abs(wrap(yaw(f.x-cam2.x,f.z-cam2.z)-yaw2)));}
  static boolean hard(ClientLevel l,Vec3 c,Vec3 t){Vec3 d=t.subtract(c);int n=(int)(d.length()*4);for(int i=1;i<n;i++){Vec3 q=c.add(d.scale(i/(double)n));var p=BlockPos.containing(q.x,q.y,q.z);if(!l.getBlockState(p).getCollisionShape(l,p).isEmpty())return false;}return true;}
  static boolean clearBody(ClientLevel l,Vec3 c,Vec3 f){double dx=f.x-c.x,dz=f.z-c.z,h=Math.hypot(dx,dz);for(double s=-.5;s<=.5;s+=.25)for(double y=.7;y<=1.8;y+=.35)if(!hard(l,c,f.add(-dz/h*s,y,dx/h*s)))return false;return true;}
  static boolean full(ClientLevel l,Vec3 c,Vec3 f){double dx=f.x-c.x,dz=f.z-c.z,h=Math.hypot(dx,dz);for(double s=-.45;s<=.45;s+=.45)for(double y=.3;y<=1.8;y+=.5){Vec3 q=f.add(-dz/h*s,y,dx/h*s);if(!sees(l,c,q)||y>1.2&&s*s<.01&&!hard(l,c,q))return false;}return true;}
  record Q(BlockPos p,BlockState s,BlockEntity e,int st){Vec3 c(){return Vec3.atCenterOf(p);}}
  record Ev(double t,Q q,boolean near){}
  /** One run (t0..t1 along pts) followed by a stop until t2. */
  static class Leg{double t0,t1,t2;List<Vec3> pts;double[] len;
    Vec3 at(double t){if(t>=t1||pts.size()<2)return pts.get(pts.size()-1);if(t<=t0)return pts.get(0);double u=(t-t0)/(t1-t0),a=.18,v=1/(1-a);double e=u<a?v*u*u/(2*a):u>1-a?1-v*(1-u)*(1-u)/(2*a):v*(u-a/2);
      double d=e*len[len.length-1];int i=1;while(i<len.length-1&&len[i]<d)i++;return pts.get(i-1).lerp(pts.get(i),(d-len[i-1])/Math.max(1e-6,len[i]-len[i-1]));}}
  static List<Leg> legs=List.of();static List<Ev> evs=List.of();static int ei;static Actor a;static Vec3 prev,camP,cam2;static double yaw2;static double yawB,yawH,endT;
  /** Read by the model mixin: swing phase, 0 stopped..1 running, stride position, 1 while waving goodbye. */
  public static float phase,run,stride,wave;
  static boolean open(ClientLevel l,double x,double y,double z){var p=BlockPos.containing(x,y,z);var s=l.getBlockState(p);return s.getFluidState().isEmpty()&&s.getCollisionShape(l,p).isEmpty();}
  static boolean sees(ClientLevel l,Vec3 c,Vec3 t){Vec3 d=t.subtract(c);int n=(int)(d.length()*3);for(int i=1;i<n;i++){Vec3 q=c.add(d.scale(i/(double)n));var p=BlockPos.containing(q.x,q.y,q.z);if(l.getBlockState(p).isSolidRender())return false;}return true;}
  static boolean ground(ClientLevel l,BlockPos p){var s=l.getBlockState(p);if(s.getCollisionShape(l,p).isEmpty())return false;String k=BuiltIn(s);return Cam.NAT.contains(k)||Cam.stage(k)==0;}
  static Vec3 foot(long k){var p=BlockPos.of(k);return new Vec3(p.getX()+.5,p.getY(),p.getZ()+.5);}
  /** Cheapest walk through cells that stay free even when the room is finished. */
  static Map<Long,Double> flood(Map<Long,Double> cost,long src,Map<Long,Long> par){Map<Long,Double> best=new HashMap<>();best.put(src,0d);var pq=new PriorityQueue<double[]>(Comparator.comparingDouble(q->q[0]));List<Long> ids=new ArrayList<>();ids.add(src);pq.add(new double[]{0,0});
    while(!pq.isEmpty()){double[] e=pq.poll();long u=ids.get((int)e[1]);if(e[0]>best.get(u))continue;var P=BlockPos.of(u);
      for(int dy=-1;dy<=1;dy++)for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++){if(dx==0&&dy==0&&dz==0)continue;var N=P.offset(dx,dy,dz);Double w=cost.get(N.asLong());if(w==null)continue;
        if(dx!=0&&dz!=0&&!(cost.containsKey(P.offset(dx,dy,0).asLong())&&cost.containsKey(P.offset(0,dy,dz).asLong())))continue;if(dy!=0&&!(cost.containsKey(P.offset(0,dy,0).asLong())||cost.containsKey(P.offset(dx,0,dz).asLong())))continue;
        double c=e[0]+Math.sqrt(dx*dx+dy*dy+dz*dz)*w;if(c<best.getOrDefault(N.asLong(),1e18)){best.put(N.asLong(),c);par.put(N.asLong(),u);ids.add(N.asLong());pq.add(new double[]{c,ids.size()-1});}}}
    return best;}
  static boolean clear(Map<Long,Double> cost,Vec3 p,Vec3 q){int n=(int)(p.distanceTo(q)*4)+1;for(int i=0;i<=n;i++){Vec3 r=p.lerp(q,i/(double)n);for(double ox=-.3;ox<=.3;ox+=.6)for(double oz=-.3;oz<=.3;oz+=.6){Double w=cost.get(BlockPos.containing(r.x+ox,r.y+.01,r.z+oz).asLong());if(w==null||w>2.4)return false;}}return true;}
  static Leg leg(Map<Long,Double> cost,Vec3 from,Vec3 to,double t0,double speed,double stop){List<Vec3> raw=new ArrayList<>();Map<Long,Long> par=new HashMap<>();long s=BlockPos.containing(from.x,from.y+.01,from.z).asLong(),e=BlockPos.containing(to.x,to.y+.01,to.z).asLong();flood(cost,s,par);
    if(s!=e&&!par.containsKey(e)){raw.add(from);raw.add(to);}else{for(long k=e;;k=par.get(k)){raw.add(0,foot(k));if(k==s)break;}}
    List<Vec3> pull=new ArrayList<>();int i=0;pull.add(raw.get(0));while(i<raw.size()-1){int j=raw.size()-1;while(j>i+1&&!clear(cost,raw.get(i),raw.get(j)))j--;pull.add(raw.get(j));i=j;}
    for(int r=0;r<2&&pull.size()>2;r++){List<Vec3> c=new ArrayList<>();c.add(pull.get(0));for(int k=0;k<pull.size()-1;k++){Vec3 x=pull.get(k),y=pull.get(k+1);if(k>0)c.add(x.lerp(y,.22));if(k<pull.size()-2)c.add(x.lerp(y,.78));}c.add(pull.get(pull.size()-1));pull=c;}
    Leg g=new Leg();g.pts=pull;g.len=new double[pull.size()];for(int k=1;k<pull.size();k++)g.len[k]=g.len[k-1]+pull.get(k).distanceTo(pull.get(k-1));g.t0=t0;g.t1=t0+Math.max(.3,g.len[g.len.length-1]/speed);g.t2=g.t1+stop;return g;}
  static Vec3 where(double t){for(Leg g:legs)if(t<g.t2)return g.at(t);return legs.get(legs.size()-1).at(1e9);}
  static void setup(Minecraft m,int[] b,double from,double to,Vec3 cam,float camYaw){var l=m.level;camP=cam;endT=to;double fx=-Math.sin(Math.toRadians(camYaw)),fz=Math.cos(Math.toRadians(camYaw));
    List<List<Q>> near=new ArrayList<>(),far=new ArrayList<>();for(int i=0;i<4;i++){near.add(new ArrayList<>());far.add(new ArrayList<>());}int all=0;
    Map<Long,Double> cost=new HashMap<>();List<Vec3> spots=new ArrayList<>(),air2=new ArrayList<>(),tops=new ArrayList<>();
    for(int Y=b[2];Y<=b[3];Y++)for(int Z=b[4];Z<=b[5];Z++)for(int X=b[0];X<=b[1];X++){var p=new BlockPos(X,Y,Z);
      if(open(l,X,Y,Z)&&open(l,X,Y+1,Z)){Vec3 f=new Vec3(X+.5,Y,Z+.5);double dc=Math.hypot(f.x-cam.x,f.z-cam.z),ah=ahead(f,cam,fx,fz);boolean gr=ground(l,p.below());cost.put(p.asLong(),1+(gr?0:.7)+(off(f,camYaw)>24?5:0)+(hard(l,cam,f.add(0,1.4,0))?0:1.6)+(Math.hypot(f.x-cam2.x,f.z-cam2.z)<4?12:0));
        double va=Math.toDegrees(Math.atan2(Y+1.2-cam.y,dc));if(off(f,camYaw)<21.5&&Math.hypot(f.x-cam2.x,f.z-cam2.z)>4.4&&dc<10.8&&va>-19&&va<13&&full(l,cam,f)&&full(l,cam2,f)){(gr?spots:air2).add(f);var u=p.below();if(!l.getBlockState(u).getCollisionShape(l,u).isEmpty())tops.add(f);}}
      var s=l.getBlockState(p);if(s.isAir())continue;String k=BuiltIn(s);if(Cam.NAT.contains(k)||k.equals("light"))continue;all++;Q q=new Q(p,s,l.getBlockEntity(p),Cam.stage(k));(q.c().distanceTo(cam)<=14&&inView(q.c(),cam,fx,fz)?near:far).get(q.st).add(q);}
    double[] w={.15,.40,.25,.20},ws=new double[5];double tw=0;for(int i=0;i<4;i++)if(near.get(i).size()+far.get(i).size()>0)tw+=w[i];ws[0]=from;for(int i=0;i<4;i++)ws[i+1]=ws[i]+(near.get(i).size()+far.get(i).size()>0?(to-from)*w[i]/tw:0);
    var rnd=new Random(7);legs=new ArrayList<>();List<Ev> out=new ArrayList<>();int[] done=new int[4];
    Vec3 at=null;double bs=-1e9;for(Vec3 f:spots){double v=-Math.abs(f.distanceTo(cam)-6)-Math.abs(ahead(f,cam,fx,fz)-.95)*30;if(v>bs){bs=v;at=f;}}if(at==null&&!air2.isEmpty())at=air2.get(0);if(at==null)throw new IllegalStateException("no standing room in view");
    double t=from;double travel=0;StringBuilder sb=new StringBuilder();
    while(t<to-.35){int st=0;while(st<3&&t+.5>=ws[st+1])st++;Map<Long,Long> par=new HashMap<>();var reach=flood(cost,BlockPos.containing(at.x,at.y+.01,at.z).asLong(),par);double aCur=Math.toDegrees(Math.atan2(at.z-cam.z,at.x-cam.x));
      Vec3 best=null;bs=-1e9;for(int src=0;src<2;src++)for(Vec3 f:src==0?spots:air2){if(src==1&&rnd.nextDouble()>.5)continue;Double rc=reach.get(BlockPos.containing(f.x,f.y+.01,f.z).asLong());if(rc==null||rc>16)continue;double d=f.distanceTo(at);if(d<3.6)continue;
        int c=0;for(Q q:near.get(st))if(q.c().distanceToSqr(f.x,f.y+1.4,f.z)<20)c++;double da=Math.abs(((Math.toDegrees(Math.atan2(f.z-cam.z,f.x-cam.x))-aCur+540)%360)-180);
        double v=2.6*Math.min(1,c/10.)+Math.min(da,38)/8.5-Math.abs(d-7)*.3-Math.abs(f.distanceTo(cam)-6.8)*.28-(src==1?(st==0||st==3?.5:1.6):0)+rnd.nextDouble()*.7;for(Leg g:legs)if(g.pts.get(g.pts.size()-1).distanceTo(f)<2.5)v-=1.4;if(v>bs){bs=v;best=f;}}
      if(best==null)break;Leg g=leg(cost,at,best,t,6.2,.42);if(g.t1>to){g.t1=Math.max(t+.3,to);}g.t2=Math.min(g.t2,Math.max(to,g.t1));legs.add(g);travel+=g.len[g.len.length-1];sb.append(String.format("%d:%+.0f°:%.1fm/%.1fs@%.1f ",st,wrap(yaw(best.x-cam.x,best.z-cam.z)-camYaw),g.len[g.len.length-1],g.t1-g.t0,best.distanceTo(cam)));
      for(int k=0;k<4;k++){double A=Math.max(ws[k],g.t0),B=Math.min(ws[k+1],g.t2);int n0=done[k]+near.get(k).size();if(B<=A||n0==0)continue;int upto=(int)Math.round(n0*(B-ws[k])/(ws[k+1]-ws[k]));int n=Math.min(near.get(k).size(),upto-done[k]);
        for(int i=0;i<n;i++){double tt=A+(B-A)*(i+.5)/n;Vec3 p=g.at(tt).add(0,1,0);Q pick=null;double pd=1e18;for(Q q:near.get(k)){double d=q.c().distanceToSqr(p)+q.p.getY()*.8;if(d<pd){pd=d;pick=q;}}near.get(k).remove(pick);out.add(new Ev(tt,pick,true));done[k]++;}}
      at=best;t=g.t2;}
    for(int k=0;k<4;k++){final double y0=1;for(Q q:near.get(k))out.add(new Ev(Math.min(to,ws[k+1]),q,true));var F=far.get(k);F.sort(Comparator.comparingDouble(q->q.p.getY()*.6+q.p.getX()*.25+Math.floorMod(q.p.hashCode()*31,3)));for(int i=0;i<F.size();i++)out.add(new Ev(ws[k]+(ws[k+1]-ws[k])*(i+.5)/F.size(),F.get(i),false));}
    out.sort(Comparator.comparingDouble(Ev::t));
    Vec3 fin=null;bs=-1e9;List<Vec3> ends=tops.isEmpty()?air2:tops;for(Vec3 f:ends){double o=off(f,camYaw),v=-Math.abs(f.distanceTo(cam2)-5.6)*.6+(o>7?2:0)-Math.abs(f.y-cam.y+1.4)*.5-(clearBody(l,cam2,f)?0:4)-(f.distanceTo(at)<1?2:0)-f.distanceTo(at)*.12;if(v>bs&&clear(cost,f,f)){bs=v;fin=f;}}
    if(fin!=null){Leg g=leg(cost,at,fin,Math.max(t,to-.2),6.2,60);legs.add(g);sb.append(String.format("end@%.1f arrives %.1fs",fin.distanceTo(cam),g.t1));endT=g.t1;}
    var dim=net.minecraft.world.level.block.Blocks.LIGHT.defaultBlockState().setValue(net.minecraft.world.level.block.LightBlock.LEVEL,9);var air=net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
    for(int i=out.size()-1;i>=0;i--){Q q=out.get(i).q;l.setBlock(q.p,q.st==3?dim:air,2|16|32,0);}
    evs=out;ei=0;if(a!=null)l.removeEntity(-777,net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);a=new Actor(l);l.addEntity(a);prev=null;stride=0;run=0;wave=0;apply(m,0,1/24.);
    Cam.log("legs "+sb);Cam.log(String.format("actor %d blocks, %d legs, %.0f blocks walked, spots %d ground %d air %d tops, end %s",all,legs.size(),travel,spots.size(),air2.size(),tops.size(),fin));}
  static String BuiltIn(BlockState s){return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();}
  static double wrap(double d){return ((d%360)+540)%360-180;}
  static double yaw(double dx,double dz){return Math.toDegrees(Math.atan2(-dx,dz));}
  static void apply(Minecraft m,double t,double dt){if(legs.isEmpty())return;var l=m.level;
    while(ei<evs.size()&&evs.get(ei).t<=t){Q q=evs.get(ei++).q;l.setBlock(q.p,q.s,2|16|32,0);if(q.e!=null){q.e.clearRemoved();l.setBlockEntity(q.e);}}
    Vec3 p=where(t),lk=null;Q h1=null,h2=null;int n=0;double lx=0,ly=0,lz=0;for(int i=ei;i<evs.size()&&n<5;i++)if(evs.get(i).near&&evs.get(i).t<t+.5){Q q=evs.get(i).q;if(h1==null)h1=q;else if(h2==null&&q.s.getBlock()!=h1.s.getBlock())h2=q;lx+=q.p.getX()+.5;ly+=q.p.getY()+.5;lz+=q.p.getZ()+.5;n++;}if(n>0)lk=new Vec3(lx/n,ly/n,lz/n);
    boolean first=prev==null;if(first)prev=p;Vec3 mv=p.subtract(prev);prev=p;double v=mv.horizontalDistance()/dt;run+=(float)((Math.min(1,v/4.5)-run)*Math.min(1,dt*14));stride+=(float)(v*dt*1.05);boolean bye=t>=endT;wave+=(float)(((bye?1:0)-wave)*Math.min(1,dt*9));
    // the back of the head carries the face, so the head always points away from the camera and the body turns under it
    double away=yaw(p.x-camP.x,p.z-camP.z),dir=v>1?yaw(mv.x,mv.z):lk!=null?yaw(lk.x-p.x,lk.z-p.z):away;double d=wrap(dir-away);if(Math.abs(d)>90)d-=180*Math.signum(d);d=bye?0:Math.max(-72,Math.min(72,d));
    double hd=lk==null?0:Math.max(-16,Math.min(16,wrap(yaw(lk.x-p.x,lk.z-p.z)-away)));if(first){yawB=away+d;yawH=away+hd;}yawB+=wrap(away+d-yawB)*Math.min(1,dt*12);yawH+=wrap(away+hd-yawH)*Math.min(1,dt*12);
    phase=(float)((t*2.7)%1);boolean up=lk!=null&&lk.y>p.y+2;double hop=(1-run)*(up?.55:.16)*Math.max(0,Math.sin(Math.PI*2*phase))*(bye?0:1)+run*.09*Math.abs(Math.sin(stride*2.2));
    a.setPos(p.x,p.y+hop,p.z);a.xo=a.xOld=p.x;a.yo=a.yOld=p.y+hop;a.zo=a.zOld=p.z;float y=(float)yawB,hy=(float)yawH;a.setYRot(hy);a.yRotO=hy;float pt=lk==null?0:(float)Math.max(-20,Math.min(20,-Math.toDegrees(Math.atan2(lk.y-p.y-1.6,Math.max(1,Math.hypot(lk.x-p.x,lk.z-p.z))))));a.setXRot(pt);a.xRotO=pt;a.yHeadRot=a.yHeadRotO=hy;a.yBodyRot=a.yBodyRotO=y;a.tickCount=(int)(t*20);
    hold(net.minecraft.world.InteractionHand.MAIN_HAND,h1);hold(net.minecraft.world.InteractionHand.OFF_HAND,h2);}
  static void hold(net.minecraft.world.InteractionHand h,Q q){a.setItemInHand(h,new net.minecraft.world.item.ItemStack(q==null?net.minecraft.world.item.Items.AIR:q.s.getBlock().asItem()));}
  static float sm(float v){v=Math.max(0,Math.min(1,v));return v*v*(3-2*v);}
  /** 0 = arm down in front, 1 = straight overhead: wind up slowly, slam quickly. */
  static float lift(float s){s=s%1;return s<.5f?sm(s/.5f):1-sm((s-.5f)/.28f);}
  static float mix(float x,float y,float k){return x+(y-x)*k;}
  public static void pose(net.minecraft.client.model.player.PlayerModel q){float c=(float)Math.cos(stride*2.2),r=run,k=lift(phase),k2=lift(phase+.5f);
    q.rightLeg.xRot=c*1.25f*r;q.leftLeg.xRot=-c*1.25f*r;q.rightLeg.zRot=.06f+.1f*(1-r);q.leftLeg.zRot=-.06f-.1f*(1-r);
    float rx=mix(mix(-.35f,-2.85f,k),mix(-.5f,-2.6f,k),r),rz=.12f+.6f*k,lx=mix(mix(-.35f,-2.85f,k2),c*1.5f,r),lz=-mix(.12f+.6f*k2,.22f,r);
    float wv=(float)Math.sin(phase*Math.PI*2);q.rightArm.xRot=mix(rx,-.1f,wave);q.rightArm.yRot=0;q.rightArm.zRot=mix(rz,2.35f+.42f*wv,wave);q.leftArm.xRot=mix(lx,0,wave);q.leftArm.yRot=0;q.leftArm.zRot=mix(lz,-.12f,wave);}
  static void clear(Minecraft m){if(a!=null&&m.level!=null)m.level.removeEntity(-777,net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);a=null;legs=List.of();evs=List.of();}
}
