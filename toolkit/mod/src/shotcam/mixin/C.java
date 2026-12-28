package shotcam.mixin;
import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.mixin.injection.*;import org.spongepowered.asm.mixin.injection.callback.*;
@Mixin(net.minecraft.client.Camera.class)
public class C{
  @Inject(method="update",at=@At("HEAD"))private void sc$u(net.minecraft.client.DeltaTracker d,CallbackInfo c){shotcam.Cam.place();}
}
