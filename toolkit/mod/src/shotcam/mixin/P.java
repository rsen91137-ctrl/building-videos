package shotcam.mixin;
import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;import net.minecraft.client.model.player.PlayerModel;import net.minecraft.client.renderer.entity.state.AvatarRenderState;
@Mixin(PlayerModel.class)
public class P{
  @Inject(method="setupAnim(Lnet/minecraft/client/renderer/entity/state/AvatarRenderState;)V",at=@At("TAIL"))private void sc$p(AvatarRenderState s,CallbackInfo c){var p=shotcam.Puppet.of(s.id);if(p==null)return;PlayerModel m=(PlayerModel)(Object)this;
    if(p.arm!=null){m.rightArm.xRot=p.arm[0];m.rightArm.yRot=p.arm[1];m.rightArm.zRot=p.arm[2];m.leftArm.xRot=p.arm[3];m.leftArm.yRot=p.arm[4];m.leftArm.zRot=p.arm[5];}
    m.head.zRot+=p.roll;boolean a=p.parts=='a';m.head.visible=m.body.visible=m.rightLeg.visible=m.leftLeg.visible=a;m.rightArm.visible=a||p.parts=='r';m.leftArm.visible=a||p.parts=='l';}
}
