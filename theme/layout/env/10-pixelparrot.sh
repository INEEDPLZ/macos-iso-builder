# Sourced by startplasma before the session starts.
# Put the PixelParrot defaults layer in front of /etc/xdg so our defaults win
# over the base distribution's, while users' own ~/.config still wins over both.
case ":${XDG_CONFIG_DIRS:-/etc/xdg}:" in
    *":/etc/xdg/pixelparrot:"*) ;;
    *) export XDG_CONFIG_DIRS="/etc/xdg/pixelparrot:${XDG_CONFIG_DIRS:-/etc/xdg}" ;;
esac

# Global menu support for GTK apps (X11 sessions; ignored where unsupported)
case ":${GTK_MODULES:-}:" in
    *":appmenu-gtk-module:"*) ;;
    *) export GTK_MODULES="${GTK_MODULES:+$GTK_MODULES:}appmenu-gtk-module" ;;
esac
