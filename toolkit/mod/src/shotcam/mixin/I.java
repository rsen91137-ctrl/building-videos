package shotcam.mixin;
import org.spongepowered.asm.mixin.*;import org.spongepowered.asm.mixin.injection.*;
@Pseudo @Mixin(targets="net.irisshaders.iris.uniforms.SystemTimeUniforms$Timer",remap=false)
public class I{
  @ModifyVariable(method="beginFrame",at=@At("HEAD"),argsOnly=true)private long sc$a(long v){return shotcam.Cam.ns(v);}
}
