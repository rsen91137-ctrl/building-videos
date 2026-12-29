package shotcam.mixin;
import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;import net.minecraft.client.renderer.entity.player.AvatarRenderer;import net.minecraft.client.renderer.entity.state.AvatarRenderState;
@Mixin(AvatarRenderer.class)
public class R{
  @Inject(method="extractRenderState(Lnet/minecraft/world/entity/Avatar;Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;F)V",at=@At("TAIL"))private void sc$r(net.minecraft.world.entity.Avatar e,AvatarRenderState s,float f,CallbackInfo c){
    if(e instanceof shotcam.Puppet p){boolean a=p.parts=='a';s.showHat=s.showJacket=s.showLeftPants=s.showRightPants=a;s.showLeftSleeve=s.showRightSleeve=a;s.showCape=false;s.nameTag=null;}}
}
