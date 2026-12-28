package shotcam.mixin;
import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;
import net.minecraft.client.model.player.PlayerModel;import net.minecraft.client.renderer.entity.state.AvatarRenderState;
@Mixin(PlayerModel.class)
public class P{
  @Inject(method="setupAnim(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V",at=@At("TAIL"))private void sc$p(AvatarRenderState s,CallbackInfo c){if(s.id==-777)shotcam.Actor.pose((PlayerModel)(Object)this);}
}
