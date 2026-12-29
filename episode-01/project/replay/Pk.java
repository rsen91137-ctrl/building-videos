public class Pk{public static void main(String[] a)throws Exception{net.minecraft.SharedConstants.tryDetectVersion();net.minecraft.server.Bootstrap.bootStrap();var w=new java.io.PrintWriter(a[0]);
 net.minecraft.network.protocol.game.GameProtocols.CLIENTBOUND_TEMPLATE.details().listPackets((t,i)->w.println(i+" "+t.id()));
 net.minecraft.network.protocol.configuration.ConfigurationProtocols.CLIENTBOUND_TEMPLATE.details().listPackets((t,i)->w.println("cfg"+i+" "+t.id()));w.close();}}
