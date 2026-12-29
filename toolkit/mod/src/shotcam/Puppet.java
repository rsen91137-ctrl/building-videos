package shotcam;
import net.minecraft.client.Minecraft;import net.minecraft.client.multiplayer.ClientLevel;import net.minecraft.client.player.RemotePlayer;import net.minecraft.world.entity.player.*;import net.minecraft.core.*;import net.minecraft.resources.Identifier;import net.minecraft.world.level.block.state.BlockState;import java.util.*;import java.nio.file.*;
/** Stand-in players driven by a file: one line per frame and figure. Client side only.
 *  skin N file wide|slim
 *  f m id villager|iron_golem x y z body head pitch hurt · f e id byte (entity event) · f c x y z stage (cracks) · f b x y z (break) · f s x y z state (set) · f p particle x y z n spread speed
 *  f id x y z body head pitch crouch swing hurt walk arms raX raY raZ laX laY laZ roll skin parts item     (parts: a = all, r / l = only that arm; arms 1 = use the arm angles, radians) */
public class Puppet extends RemotePlayer{
  static final Map<Integer,Puppet> live=new HashMap<>();static final Map<Integer,PlayerSkin> skins=new HashMap<>();static final List<List<String[]>> frames=new ArrayList<>();static final Map<Integer,net.minecraft.world.entity.Mob> mobs=new HashMap<>();static int last=-1;static final Map<BlockPos,BlockState> undo=new LinkedHashMap<>();static void put(ClientLevel l,BlockPos p,BlockState s){undo.putIfAbsent(p,l.getBlockState(p));l.setBlock(p,s,2|16|32,0);}
  public float[] arm;public float roll;public char parts='a';PlayerSkin skin;float swing=-1;
  Puppet(ClientLevel l,int n){super(l,new com.mojang.authlib.GameProfile(new UUID(0x4000L,0x8000000000000000L+900+n),"P"+n));setId(-900-n);}
  @Override public void tick(){} @Override public void aiStep(){}
  @Override public PlayerSkin getSkin(){return skin;}
  @Override public SwingDescription getCurrentSwing(){return new SwingDescription(net.minecraft.world.InteractionHand.MAIN_HAND,net.minecraft.world.item.component.SwingAnimation.DEFAULT,6);}
  @Override public float getSwingAnimation(float p){return Math.max(0,swing);}
  @Override public boolean isSwinging(){return swing>=0;}
  public static Puppet of(int id){return id<=-900?live.get(id):null;}
  static void load(Minecraft m,Path f)throws Exception{clear(m);frames.clear();for(String s:Files.readAllLines(f)){String[] w=s.trim().split("\\s+");if(w[0].isEmpty())continue;
      if(w[0].equals("skin")){int n=Integer.parseInt(w[1]);var id=Identifier.fromNamespaceAndPath("shotcam","p"+n);try(var in=Files.newInputStream(Cam.DIR.resolve(w[2]))){var img=com.mojang.blaze3d.platform.NativeImage.read(in);m.getTextureManager().register(id,new net.minecraft.client.renderer.texture.DynamicTexture(()->"p"+n,img));}
        skins.put(n,PlayerSkin.insecure(new ClientAsset.ResourceTexture(id,id),null,null,w[3].equals("slim")?PlayerModelType.SLIM:PlayerModelType.WIDE));continue;}
      int i=Integer.parseInt(w[0]);while(frames.size()<=i)frames.add(new ArrayList<>());frames.get(i).add(w);}
    apply(m,0,1/24.);Cam.log("puppets "+live.size()+" frames "+frames.size());}
  static void apply(Minecraft m,int i,double dt){if(frames.isEmpty())return;while(last<Math.min(i,frames.size()-1)){last++;for(String[] w:frames.get(last))if("ecbsp".contains(w[1]))try{event(m,w);}catch(Exception e){Cam.log("ERR "+String.join(" ",w)+" "+e);}}
    for(String[] w:frames.get(Math.min(i,frames.size()-1))){if(w[1].equals("m")){mob(m,w,i);continue;}if(!Character.isDigit(w[1].charAt(0)))continue;int n=Integer.parseInt(w[1]);Puppet a=live.get(-900-n);boolean first=a==null;if(first){a=new Puppet(m.level,n);live.put(-900-n,a);}
      float[] v=new float[22];for(int k=2;k<21;k++)v[k]=k==20?0:Float.parseFloat(w[k]);double x=Double.parseDouble(w[2]),y=Double.parseDouble(w[3]),z=Double.parseDouble(w[4]);
      a.setPos(x,y,z);a.xo=a.xOld=x;a.yo=a.yOld=y;a.zo=a.zOld=z;a.yBodyRot=a.yBodyRotO=v[5];a.setYRot(v[6]);a.yRotO=a.yHeadRot=a.yHeadRotO=v[6];a.setXRot(v[7]);a.xRotO=v[7];
      a.setPose(v[8]>.5?net.minecraft.world.entity.Pose.CROUCHING:net.minecraft.world.entity.Pose.STANDING);a.swing=v[9];a.hurtTime=v[10]>0?(int)Math.ceil(v[10]*10):0;a.hurtDuration=10;a.setOnGround(true);a.tickCount=(int)(i*dt*20);
      a.walkAnimation.update(v[11],.4f,(float)(dt*20));a.arm=v[12]>.5?Arrays.copyOfRange(v,13,19):null;a.roll=v[19];a.skin=skins.get(Integer.parseInt(w[20]));a.parts=w[21].charAt(0);a.setItemInHand(net.minecraft.world.InteractionHand.MAIN_HAND,w.length>22&&!w[22].equals("-")?new net.minecraft.world.item.ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.getValue(Identifier.parse(w[22]))):net.minecraft.world.item.ItemStack.EMPTY);a.setItemInHand(net.minecraft.world.InteractionHand.OFF_HAND,w.length>23&&!w[23].equals("-")?new net.minecraft.world.item.ItemStack(net.minecraft.core.registries.BuiltInRegistries.ITEM.getValue(Identifier.parse(w[23]))):net.minecraft.world.item.ItemStack.EMPTY);if(first)m.level.addEntity(a);}}
  static BlockPos at(String[] w,int k){return new BlockPos(Integer.parseInt(w[k]),Integer.parseInt(w[k+1]),Integer.parseInt(w[k+2]));}
  static void event(Minecraft m,String[] w)throws Exception{var l=m.level;switch(w[1]){
    case "e":mobs.get(Integer.parseInt(w[2])).handleEntityEvent(Byte.parseByte(w[3]));break;
    case "c":{var p=at(w,2);l.destroyBlockProgress(p.hashCode(),p,Integer.parseInt(w[5]));break;}
    case "b":{var p=at(w,2);l.destroyBlockProgress(p.hashCode(),p,-1);l.addDestroyBlockEffect(p,l.getBlockState(p));put(l,p,net.minecraft.world.level.block.Blocks.AIR.defaultBlockState());break;}
    case "s":put(l,at(w,2),net.minecraft.commands.arguments.blocks.BlockStateParser.parseForBlock(net.minecraft.core.registries.BuiltInRegistries.BLOCK,w[5],false).blockState());break;
    case "p":{var t=(net.minecraft.core.particles.ParticleOptions)net.minecraft.core.registries.BuiltInRegistries.PARTICLE_TYPE.getValue(Identifier.parse(w[2]));var r=new Random(last);double s=Double.parseDouble(w[7]),v=Double.parseDouble(w[8]);for(int k=0;k<Integer.parseInt(w[6]);k++)l.addParticle(t,Double.parseDouble(w[3])+r.nextGaussian()*s,Double.parseDouble(w[4])+r.nextGaussian()*s,Double.parseDouble(w[5])+r.nextGaussian()*s,r.nextGaussian()*v,r.nextGaussian()*v,r.nextGaussian()*v);}}}
  static void mob(Minecraft m,String[] w,int i){int n=Integer.parseInt(w[2]);var a=mobs.get(n);if(a==null){var c=net.minecraft.world.entity.EntitySpawnReason.COMMAND;a=w[3].equals("iron_golem")?net.minecraft.world.entity.EntityTypes.IRON_GOLEM.create(m.level,c):net.minecraft.world.entity.EntityTypes.VILLAGER.create(m.level,c);a.setId(-950-n);
      if(a instanceof net.minecraft.world.entity.npc.villager.Villager v){String[] q=w[3].split("[:]");var R=net.minecraft.core.registries.BuiltInRegistries.VILLAGER_PROFESSION;var D=net.minecraft.core.registries.BuiltInRegistries.VILLAGER_TYPE;
        if(q.length>1)v.setVillagerData(v.getVillagerData().withProfession(R.getOrThrow(net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.VILLAGER_PROFESSION,Identifier.parse(q[1])))));
        if(q.length>2)v.setVillagerData(v.getVillagerData().withType(D.getOrThrow(net.minecraft.resources.ResourceKey.create(net.minecraft.core.registries.Registries.VILLAGER_TYPE,Identifier.parse(q[2])))));}}
    double x=Double.parseDouble(w[4]),y=Double.parseDouble(w[5]),z=Double.parseDouble(w[6]);float b=Float.parseFloat(w[7]),h=Float.parseFloat(w[8]),p=Float.parseFloat(w[9]),u=Float.parseFloat(w[10]);
    double d=Math.hypot(x-a.getX(),z-a.getZ());a.setPos(x,y,z);a.xo=a.xOld=x;a.yo=a.yOld=y;a.zo=a.zOld=z;a.setDeltaMovement(0,0,0);a.yBodyRot=a.yBodyRotO=b;a.setYRot(h);a.yRotO=a.yHeadRot=a.yHeadRotO=h;a.setXRot(p);a.xRotO=p;a.setOnGround(true);a.hurtTime=u>0?(int)Math.ceil(u*10):0;a.hurtDuration=10;
    if(!mobs.containsKey(n)){mobs.put(n,a);m.level.addEntity(a);}else a.walkAnimation.update((float)Math.min(1,d*4),.4f,1);}
  static void clear(Minecraft m){for(var a:mobs.values())if(m.level!=null)m.level.removeEntity(a.getId(),net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);mobs.clear();last=-1;if(m.level!=null)undo.forEach((p,b)->m.level.setBlock(p,b,2|16|32,0));undo.clear();for(int id:live.keySet())if(m.level!=null)m.level.removeEntity(id,net.minecraft.world.entity.Entity.RemovalReason.DISCARDED);live.clear();}
}
