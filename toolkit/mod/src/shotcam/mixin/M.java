package shotcam.mixin;
import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(net.minecraft.client.Minecraft.class)
public class M{
  @Inject(method="runTick",at=@At("TAIL"))private void sc$t(boolean b,CallbackInfo c){shotcam.Cam.frame();}
}
