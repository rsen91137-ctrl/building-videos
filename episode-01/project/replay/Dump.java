import net.minecraft.world.level.block.Block;
public class Dump{public static void main(String[] a)throws Exception{net.minecraft.SharedConstants.tryDetectVersion();net.minecraft.server.Bootstrap.bootStrap();var w=new java.io.PrintWriter(a[0]);
 for(int i=0;i<Block.BLOCK_STATE_REGISTRY.size();i++){var s=Block.BLOCK_STATE_REGISTRY.byId(i);w.println(net.minecraft.commands.arguments.blocks.BlockStateParser.serialize(s));}w.close();
 w=new java.io.PrintWriter(a[0]+".ent");for(var t:net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE)w.println(net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getId(t)+" "+net.minecraft.core.registries.BuiltInRegistries.ENTITY_TYPE.getKey(t));w.close();
 w=new java.io.PrintWriter(a[0]+".item");for(var t:net.minecraft.core.registries.BuiltInRegistries.ITEM)w.println(net.minecraft.core.registries.BuiltInRegistries.ITEM.getId(t)+" "+net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(t));w.close();}}
