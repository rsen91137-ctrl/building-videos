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
  record Q(BlockPos p,BlockState s,BlockEntity e,int st){Vec3 c(){return Vec3.atCenterOf(p);}}
  record Ev(double t,Q q,boolean hand){}
  /** One walk (t0..t1 along pts) followed by a stop until t2. */
  static class Leg{double t0,t1,t2;List<Vec3> pts;double[] len;
    Vec3 at(double t){if(t>=t1||pts.size()<2)return pts.get(pts.size()-1);if(t<=t0)return pts.get(0);double u=(t-t0)/(t1-t0),a=Math.min(.3,.16/(t1-t0)),v=1/(1-a);double e=u<a?v*u*u/(2*a):u>1-a?1-v*(1-u)*(1-u)/(2*a):v*(u-a/2);
      double d=e*len[len.length-1];int i=1;while(i<len.length-1&&len[i]<d)i++;return pts.get(i-1).lerp(pts.get(i),(d-len[i-1])/Math.max(1e-6,len[i]-len[i-1]));}}
  static List<Leg> legs=List.of();static List<Ev> evs=List.of();static int ei,swingNo;static Actor a;static double lift;static Vec3 prev,camP,cam2,look;static Q held;static double yaw2,yawB,yawH,pitH,endT;
  static final double SPEED=4.6,SWING=.32;float swing=-1;
  @Override public SwingDescription getCurrentSwing(){return new SwingDescription(net.minecraft.world.InteractionHand.MAIN_HAND,net.minecraft.world.item.component.SwingAnimation.DEFAULT,6);}
  @Override public float getSwingAnimation(float p){return Math.max(0,swing);}
  @Override public boolean isSwinging(){return swing>=0;}
  static double top(ClientLevel l,BlockPos p){var s=l.getBlockState(p);if(!s.getFluidState().isEmpty())return 9;var c=s.getCollisionShape(l,p);return c.isEmpty()?0:c.max(Direction.Axis.Y);}
  /** Feet can be in this cell once the room is finished: natural full block below, two free cells. */
  static boolean walk(ClientLevel l,BlockPos p){var d=l.getBlockState(p.below());return Cam.NAT.contains(BuiltIn(d))&&top(l,p.below())==1&&top(l,p)<=.5&&top(l,p.above())==0&&(top(l,p)<.2||top(l,p.above(2))==0);}
  /** Height of the floor under him right now: steps onto a slab only once it has been laid. */
  static double step(ClientLevel l,Vec3 p){double h=0;for(double ox=-.25;ox<=.25;ox+=.5)for(double oz=-.25;oz<=.25;oz+=.5){double q=top(l,BlockPos.containing(p.x+ox,p.y+.01,p.z+oz));if(q<=.5)h=Math.max(h,q);}return h;}
  static double shown(ClientLevel l,Vec3 c,Vec3 f){double n=0;for(double y=.2;y<1.8;y+=.4)if(hard(l,c,f.add(0,y,0)))n++;return n/4;}
  static boolean hard(ClientLevel l,Vec3 c,Vec3 t){Vec3 d=t.subtract(c);int n=(int)(d.length()*4);for(int i=1;i<n;i++){Vec3 q=c.add(d.scale(i/(double)n));var p=BlockPos.containing(q.x,q.y,q.z);var h=l.getBlockState(p).getCollisionShape(l,p);if(!h.isEmpty()&&h.bounds().move(p.getX(),p.getY(),p.getZ()).contains(q))return false;}return true;}
  static double wrap(double d){return ((d%360)+540)%360-180;}
  static double yaw(double dx,double dz){return Math.toDegrees(Math.atan2(-dx,dz));}
  /** Degrees off the picture centre, worst of the first and last camera position. */
  static double off(Vec3 f,double yaw1){return Math.max(Math.abs(wrap(yaw(f.x-camP.x,f.z-camP.z)-yaw1)),Math.abs(wrap(yaw(f.x-cam2.x,f.z-cam2.z)-yaw2)));}
  static Vec3 foot(long k){var p=BlockPos.of(k);return new Vec3(p.getX()+.5,p.getY(),p.getZ()+.5);}
  static long key(Vec3 v){return BlockPos.containing(v.x,v.y+.01,v.z).asLong();}
  static Map<Long,Double> flood(Map<Long,Double> cost,long src,Map<Long,Long> par){Map<Long,Double> best=new HashMap<>();best.put(src,0d);var pq=new PriorityQueue<double[]>(Comparator.comparingDouble(q->q[0]));List<Long> ids=new ArrayList<>();ids.add(src);pq.add(new double[]{0,0});
    while(!pq.isEmpty()){double[] e=pq.poll();long u=ids.get((int)e[1]);if(e[0]>best.get(u))continue;var P=BlockPos.of(u);
      for(int dz=-1;dz<=1;dz++)for(int dx=-1;dx<=1;dx++){if(dx==0&&dz==0)continue;long N=P.offset(dx,0,dz).asLong();Double w=cost.get(N);if(w==null)continue;if(dx!=0&&dz!=0&&!(cost.containsKey(P.offset(dx,0,0).asLong())&&cost.containsKey(P.offset(0,0,dz).asLong())))continue;
        double c=e[0]+Math.sqrt(dx*dx+dz*dz)*w;if(c<best.getOrDefault(N,1e18)){best.put(N,c);par.put(N,u);ids.add(N);pq.add(new double[]{c,ids.size()-1});}}}
    return best;}
  static boolean clear(Map<Long,Double> cost,Vec3 p,Vec3 q){int n=(int)(p.distanceTo(q)*5)+1;for(int i=0;i<=n;i++){Vec3 r=p.lerp(q,i/(double)n);for(double ox=-.3;ox<=.3;ox+=.6)for(double oz=-.3;oz<=.3;oz+=.6)if(!cost.containsKey(key(r.add(ox,0,oz))))return false;}return true;}
  static Leg leg(Map<Long,Double> cost,Vec3 from,Vec3 to,double t0,double stop){List<Vec3> raw=new ArrayList<>();Map<Long,Long> par=new HashMap<>();long s=key(from),e=key(to);flood(cost,s,par);
    for(long k=e;;k=par.get(k)){raw.add(0,foot(k));if(k==s)break;}
    List<Vec3> pull=new ArrayList<>();int i=0;pull.add(raw.get(0));while(i<raw.size()-1){int j=raw.size()-1;while(j>i+1&&!clear(cost,raw.get(i),raw.get(j)))j--;pull.add(raw.get(j));i=j;}
    for(int r=0;r<3&&pull.size()>2;r++){List<Vec3> c=new ArrayList<>();c.add(pull.get(0));for(int k=0;k<pull.size()-1;k++){Vec3 x=pull.get(k),y=pull.get(k+1);if(k>0)c.add(x.lerp(y,.2));if(k<pull.size()-2)c.add(x.lerp(y,.8));}c.add(pull.get(pull.size()-1));pull=c;}
    Leg g=new Leg();g.pts=pull;g.len=new double[pull.size()];for(int k=1;k<pull.size();k++)g.len[k]=g.len[k-1]+pull.get(k).distanceTo(pull.get(k-1));g.t0=t0;g.t1=t0+Math.max(.25,g.len[g.len.length-1]/SPEED);g.t2=g.t1+stop;return g;}
  static Vec3 where(double t){for(Leg g:legs)if(t<g.t2)return g.at(t);return legs.get(legs.size()-1).at(1e9);}
  static void setup(Minecraft m,int[] b,double from,double to,Vec3 cam,float camYaw){var l=m.level;camP=cam;
    List<List<Q>> left=new ArrayList<>();for(int i=0;i<4;i++)left.add(new ArrayList<>());int all=0;Map<Long,Double> cost=new HashMap<>();
    for(int Y=b[2];Y<=b[3];Y++)for(int Z=b[4];Z<=b[5];Z++)for(int X=b[0];X<=b[1];X++){var p=new BlockPos(X,Y,Z);if(walk(l,p)){Vec3 f=foot(p.asLong());double o=off(f,camYaw);cost.put(p.asLong(),1d+(top(l,p)>.2?.4:0)+(o>25?1.5:0)+(Math.hypot(f.x-cam2.x,f.z-cam2.z)<3.2?8:0)+(hard(l,cam,f.add(0,1.4,0))?0:1));}
      var s=l.getBlockState(p);if(s.isAir())continue;String k=BuiltIn(s);if(Cam.NAT.contains(k)||k.equals("light"))continue;all++;left.get(Cam.stage(k)).add(new Q(p,s,l.getBlockEntity(p),Cam.stage(k)));}
    // keep only the floor he can reach from the best-looking starting point
    List<Vec3> spots=new ArrayList<>();Set<Long> seen=new HashSet<>();for(long k:cost.keySet()){if(seen.contains(k))continue;var comp=flood(cost,k,new HashMap<>()).keySet();seen.addAll(comp);List<Vec3> S=new ArrayList<>();
      for(long c:comp){Vec3 f=foot(c);double d2=Math.hypot(f.x-cam2.x,f.z-cam2.z),low=Math.toDegrees(Math.atan2(cam2.y-f.y-.5,d2));if(off(f,camYaw)<23&&d2>3.4&&d2<11&&low<41&&hard(l,cam,f.add(0,1.5,0))&&hard(l,cam2,f.add(0,1.5,0))&&hard(l,cam2,f.add(0,1,0)))S.add(f);}if(S.size()>spots.size())spots=S;}
    if(spots.size()<4)throw new IllegalStateException("only "+spots.size()+" standing places in view");
    double[] w={.16,.42,.24,.18},ws=new double[5];int[] n0=new int[4],done=new int[4];double tw=0;for(int i=0;i<4;i++){n0[i]=left.get(i).size();if(n0[i]>0)tw+=w[i];}ws[0]=from;for(int i=0;i<4;i++)ws[i+1]=ws[i]+(n0[i]>0?(to-from)*w[i]/tw:0);
    var rnd=new Random(11);legs=new ArrayList<>();List<Ev> out=new ArrayList<>();Vec3 at=null;double bs=-1e9;for(Vec3 f:spots){double v=-Math.abs(f.distanceTo(cam)-7.5)-off(f,camYaw)*.1;if(v>bs){bs=v;at=f;}}
    double t=from,travel=0;StringBuilder sb=new StringBuilder();
    while(t<to-.3){int st=0;while(st<3&&t+.6>=ws[st+1])st++;Map<Long,Long> par=new HashMap<>();var reach=flood(cost,key(at),par);double aCur=yaw(at.x-cam.x,at.z-cam.z);Vec3 best=null;bs=-1e9;
      for(Vec3 f:spots){Double rc=reach.get(key(f));double d=f.distanceTo(at);if(rc==null||rc>26||d<2)continue;int c=0;for(Q q:left.get(st))if(q.c().distanceToSqr(f.x,f.y+1.4,f.z)<22)c++;
        double v=2.2*Math.min(1,c/14.)+Math.min(35,Math.abs(wrap(yaw(f.x-cam.x,f.z-cam.z)-aCur)))/12-Math.abs(d-5.5)*.3-Math.abs(f.distanceTo(cam)-7)*.35+2.2*shown(l,cam2,f)-(rc-d)*.2-(d<3?1:0)+rnd.nextDouble()*.6;for(Leg g:legs)if(g.at(1e9).distanceTo(f)<2.5)v-=1.5;if(v>bs){bs=v;best=f;}}
      if(best==null){StringBuilder q=new StringBuilder();for(Vec3 f:spots)q.append(String.format("(%.0f,%.0f) ",f.x-.5,f.z-.5));Cam.log("stuck at "+at+" places "+q);break;}Leg g=leg(cost,at,best,t,.55);if(g.t2>to)g.t2=Math.max(g.t1,to);legs.add(g);travel+=g.len[g.len.length-1];sb.append(String.format("%d:%+.0f:%.1fm/%.1fs@%.1f ",st,wrap(yaw(best.x-cam.x,best.z-cam.z)-camYaw),g.len[g.len.length-1],g.t1-g.t0,best.distanceTo(cam)));at=best;t=g.t2;}
    // whatever comes within arm's length goes down by hand as he passes; the rest of the room fills up meanwhile
    double end=Math.max(to,t);for(int k=0;k<4;k++){List<double[]> H=new ArrayList<>();List<Q> F=new ArrayList<>(),L=left.get(k);for(int i=0;i<L.size();i++){Vec3 c=L.get(i).c();double bt=0,bd=1e18;for(double tt=ws[k];tt<ws[k+1];tt+=.08){Vec3 p=where(tt).add(0,1.2,0);double d=p.distanceTo(c)+(p.distanceTo(c)<1?2:0);if(d<bd){bd=d;bt=tt;}}if(bd<4.6)H.add(new double[]{bt,i});else F.add(L.get(i));}
      H.sort(Comparator.comparingDouble(h->h[0]));int nh=H.size();double gap=(ws[k+1]-ws[k])/Math.max(1,nh);for(int i=0;i<nh;i++){double even=ws[k]+gap*(i+.5);out.add(new Ev(H.get(i)[0]*.6+even*.4,L.get((int)H.get(i)[1]),true));}
      Vec3 mid=where((ws[k]+ws[k+1])/2);F.sort(Comparator.comparingDouble(q->q.c().distanceTo(mid)+q.p.getY()*.4));for(int i=0;i<F.size();i++)out.add(new Ev(ws[k]+(ws[k+1]-ws[k])*(i+.5)/F.size(),F.get(i),false));}
    out.sort(Comparator.comparingDouble(Ev::t));
    Vec3 fin=null;bs=-1e9;var near=flood(cost,key(at),new HashMap<>());for(Vec3 f:spots){if(near.getOrDefault(key(f),99d)>7)continue;double o=off(f,camYaw),d=f.distanceTo(at),v=-Math.abs(f.distanceTo(cam2)-7)*.6+(o>6&&o<17?1:0)+3*shown(l,cam2,f)-Math.abs(d-3)*.25;if(d>1&&v>bs){bs=v;fin=f;}}
    if(fin!=null){Leg g=leg(cost,at,fin,end,60);legs.add(g);sb.append(String.format("end@%.1f arrives %.1fs",fin.distanceTo(cam),g.t1));endT=g.t1;}else endT=end;
    var dim=net.minecraft.world.level.block.Blocks.LIGHT.defaultBlockState().setValue(net.minecraft.world.level.block.LightBlock.LEVEL,9);var air=net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
    for(int i=out.size()-1;i>=0;i--){Q q=out.get(i).q;l.setBlock(q.p,q.st==3?dim:air,2|16|32,0);}
    evs=out;ei=0;swingNo=-1;look=null;held=null;if(a!=null)l.removeEntity(-777,net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);a=new Actor(l);l.addEntity(a);prev=null;apply(m,0,1/24.);long hand=out.stream().filter(Ev::hand).count();
    {StringBuilder q=new StringBuilder();for(Vec3 f:spots)q.append(String.format("(%.0f,%.0f) ",f.x-.5,f.z-.5));Cam.log("places "+q);}Cam.log("legs "+sb);Cam.log(String.format("actor %d blocks (%d within reach), %d legs, %.0f blocks walked, %d floor cells, %d standing places",all,hand,legs.size(),travel,cost.size(),spots.size()));}
  static String BuiltIn(BlockState s){return net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(s.getBlock()).getPath();}
  static void apply(Minecraft m,double t,double dt){if(legs.isEmpty())return;var l=m.level;
    while(ei<evs.size()&&evs.get(ei).t<=t){Q q=evs.get(ei++).q;l.setBlock(q.p,q.s,2|16|32,0);if(q.e!=null){q.e.clearRemoved();l.setBlockEntity(q.e);}}
    Vec3 p=where(t);boolean first=prev==null;double st=step(l,p);lift=first?st:lift+(st-lift)*Math.min(1,dt*14);p=p.add(0,lift,0);if(first)prev=p;Vec3 mv=p.subtract(prev);prev=p;double v=mv.horizontalDistance()/dt,away=yaw(p.x-camP.x,p.z-camP.z);Vec3 eye=p.add(0,1.62,0);
    // one ordinary right-click per swing: look at a block about to go down, swing, next
    int no=(int)Math.floor(t/SWING);if(no!=swingNo){swingNo=no;Q pick=null;double bs=-1e9;for(int i=ei;i<evs.size()&&evs.get(i).t<t+SWING;i++)if(evs.get(i).hand){Q q=evs.get(i).q;Vec3 d=q.c().subtract(eye);double g=Math.cos(Math.toRadians(wrap(yaw(d.x,d.z)-away)))-(v>1?Math.abs(wrap(yaw(d.x,d.z)-yaw(mv.x,mv.z)))/60:0)-Math.abs(d.y)*.1;if(g>bs){bs=g;pick=q;}}
      a.swing=pick==null?-1:0;if(pick!=null){look=pick.c();held=pick;}else look=null;}
    if(a.swing>=0)a.swing=(float)Math.min(.999,(t/SWING-swingNo)/.85);if(t>=endT){look=null;held=null;a.swing=-1;}
    double body=v>.8?yaw(mv.x,mv.z):look!=null?yaw(look.x-p.x,look.z-p.z):t>=endT?away:yawB,head=look!=null?yaw(look.x-p.x,look.z-p.z):v>.8?body:t>=endT?away:yawH,pit=look==null?4:Math.max(-50,Math.min(50,-Math.toDegrees(Math.atan2(look.y-eye.y,Math.max(.6,Math.hypot(look.x-p.x,look.z-p.z))))));
    if(first){yawB=yawH=v>.8||look!=null?head:away;pitH=pit;}yawB+=wrap(body-yawB)*Math.min(1,dt*9);double hd=Math.max(-65,Math.min(65,wrap(head-yawB)));yawH+=wrap(yawB+hd-yawH)*Math.min(1,dt*10);pitH+=(pit-pitH)*Math.min(1,dt*10);
    a.setPos(p.x,p.y,p.z);a.xo=a.xOld=p.x;a.yo=a.yOld=p.y;a.zo=a.zOld=p.z;float y=(float)yawB,hy=(float)yawH,pt=(float)pitH;a.setYRot(hy);a.yRotO=hy;a.setXRot(pt);a.xRotO=pt;a.yHeadRot=a.yHeadRotO=hy;a.yBodyRot=a.yBodyRotO=y;a.tickCount=(int)(t*20);a.setOnGround(true);
    a.walkAnimation.update((float)Math.min(1,v/20*4),.4f,(float)(dt*20));
    a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,new net.minecraft.world.item.ItemStack(held==null?net.minecraft.world.item.Items.AIR:held.s.getBlock().asItem()));}
  static void clear(Minecraft m){if(a!=null&&m.level!=null)m.level.removeEntity(-777,net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);a=null;legs=List.of();evs=List.of();}
}
