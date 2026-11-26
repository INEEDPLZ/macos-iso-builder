// PixelParrot default desktop layout: macOS-style top bar + centred dock.
// Used by plasmashell when a user logs in for the first time (and by
// "Global Theme > Apply > Desktop and window layout" in System Settings).

// ---- wallpaper on every desktop -------------------------------------------
var allDesktops = desktops();
for (var i = 0; i < allDesktops.length; i++) {
    var d = allDesktops[i];
    d.wallpaperPlugin = "org.kde.image";
    d.currentConfigGroup = ["Wallpaper", "org.kde.image", "General"];
    d.writeConfig("Image", "/usr/share/wallpapers/PixelParrot/");
    d.writeConfig("FillMode", "2"); // preserve aspect crop
}

// ---- top bar (menu bar) ------------------------------------------------------
var top = new Panel;
top.location = "top";
top.height = Math.round(gridUnit * 1.4);
top.floating = false;
top.hiding = "none";

var menu = top.addWidget("org.kde.plasma.kickoff");
menu.currentConfigGroup = ["General"];
menu.writeConfig("icon", "start-here-pixelparrot");
menu.writeConfig("favoritesPortedToKAstats", "true");

top.addWidget("org.kde.plasma.appmenu");   // global menu (File Edit View ...)
top.addWidget("org.kde.plasma.panelspacer");
top.addWidget("org.kde.plasma.systemtray");

var clock = top.addWidget("org.kde.plasma.digitalclock");
clock.currentConfigGroup = ["Appearance"];
clock.writeConfig("showDate", "true");
clock.writeConfig("dateFormat", "custom");
clock.writeConfig("customDateFormat", "ddd d MMM");
clock.writeConfig("dateDisplayFormat", "BesideTime");
clock.writeConfig("fontFamily", "Departure Mono");

// ---- bottom dock ---------------------------------------------------------------
var dock = new Panel;
dock.location = "bottom";
dock.height = Math.round(gridUnit * 3.2);
dock.alignment = "center";
dock.lengthMode = "fit";        // shrink to its icons, like a dock
dock.floating = true;
dock.hiding = "dodgewindows";   // get out of the way of maximised windows

var tasks = dock.addWidget("org.kde.plasma.icontasks");
tasks.currentConfigGroup = ["General"];
tasks.writeConfig("launchers", [
    "applications:org.kde.dolphin.desktop",
    "applications:org.kde.konsole.desktop",
    "applications:firefox-esr.desktop",
    "applications:pixelparrot-toolbox.desktop",
    "applications:org.kde.kate.desktop",
    "applications:systemsettings.desktop"
].join(","));
tasks.writeConfig("showOnlyCurrentDesktop", "false");
tasks.writeConfig("groupingStrategy", "1");
tasks.writeConfig("iconSpacing", "2");
tasks.writeConfig("indicateAudioStreams", "true");

dock.addWidget("org.kde.plasma.marginsseparator");
var trash = dock.addWidget("org.kde.plasma.trash");
