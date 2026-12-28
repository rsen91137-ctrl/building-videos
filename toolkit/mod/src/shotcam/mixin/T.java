package shotcam.mixin;
import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.mixin.injection.*;
@Mixin(targets="net.minecraft.client.DeltaTracker$Timer")
public class T{
  @ModifyVariable(method="advanceGameTime",at=@At("HEAD"),argsOnly=true)private long sc$a(long v){return shotcam.Cam.ms(v);}
  @ModifyVariable(method="advanceRealTime",at=@At("HEAD"),argsOnly=true)private long sc$b(long v){return shotcam.Cam.ms(v);}
}
