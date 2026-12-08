# Hardware qualification

**Reference laptop** Lenovo IdeaPad 5 2-in-1 14IAL10 (83KR), Intel Core Ultra 5 225U, integrated graphics, 8 GiB RAM, 1920×1200 touchscreen, NVMe and UEFI. This is a test target. No sample of this model has been tested.

| Component | Implementation | What to verify on the device |
|---|---|---|
| Graphics and display | Kernel modesetting, Mesa, Intel and Radeon Vulkan; preferred display mode and fractional scale | Internal and external outputs, hot-plug, brightness keys, suspend and low-power rendering |
| Touch and pen | Hyprland/libinput, output mapping for the internal display, pen transform | Four screen corners at 0°, 90°, 180°, 270°; pen pressure, palm rejection and external tablets |
| Convertible switch | Session reads reported switches and binds tablet on/off events | Hinge transitions, switch name and initial posture on boot while folded |
| Rotation | IIO sensor proxy events; manual rotate and rotation lock | Sensor mount matrix, orientation and multi-display behavior |
| Input methods | Squeekboard for the session; Qt Virtual Keyboard for SDDM | Show/hide from Control Center, automatic activation in native clients, OSK after resume and on the login screen |
| Connectivity and sound | NetworkManager, BlueZ, PipeWire, WirePlumber, ALSA UCM and SOF firmware | Wireless scan/roam, Bluetooth audio, microphone and speakers after resume |
| Storage and power | Kernel NVMe, Btrfs/ext4, power-profiles-daemon, systemd-logind | Correct SSD model and size, thermal data, lid action, battery reporting and repeated suspend cycles |
| Webcam and USB | Kernel drivers and distribution firmware | UVC cameras, USB devices and machine-specific Intel IPU camera support |

Use `hyprctl -j devices`, `hyprctl -j monitors`, `monitor-sensor --accel` and `powerprofilesctl list` to inspect what the hardware reports. Record the kernel version and the exact ISO digest with any result. Compare the laptop's nominal and actual model identifier using `cat /sys/class/dmi/id/product_name`. Avoid publishing serial numbers.

Hyprland 0.57 exposes touchscreen edge workspace switching and separate touch and tablet transforms. NEXORA uses the native edge gesture with a user toggle. Hyprgrass adds more gesture types but is a compositor plugin with version-sensitive integration. Additional global gestures are deferred until tested against the pinned compositor. [Hyprland input options](https://wiki.hypr.land/0.57.0/configuring/core/config-options/) · [Hyprgrass upstream](https://github.com/horriblename/hyprgrass)

Squeekboard is packaged in the official repository and exposes a visibility control for the session. Maliit is another input-method implementation. Selecting one avoids competing input methods on a seat. No cross-toolkit activation, SDDM keyboard or hardware switch behavior has been certified. [Arch Squeekboard package](https://archlinux.org/packages/extra/x86_64/squeekboard/) · [Hyprland switch bindings](https://wiki.hypr.land/0.57.0/configuring/core/binds/switches/)
