::Ry21DropFists.settingsFile <- "ry21_drop_fists.txt";

::Ry21DropFists.defaultSettings <-
	"// RY21's Drop & Fists settings\n" +
	"// Change a number, save, then restart the map. Delete this file to get the defaults back.\n" +
	"\n" +
	"// Damage of one punch\n" +
	"common_damage = 18 // health taken from a common infected, which has 50\n" +
	"special_damage_percent = 25 // % of full health: Smoker, Boomer, Hunter, Spitter, Jockey\n" +
	"charger_damage_percent = 10 // % of full health\n" +
	"witch_damage_percent = 15 // % of full health\n" +
	"tank_damage_percent = 3 // % of full health\n" +
	"\n" +
	"// Does a punch make them stumble? 1 = yes, 0 = no\n" +
	"common_stagger = 1\n" +
	"special_stagger = 1\n" +
	"charger_stagger = 1\n" +
	"witch_stagger = 1\n" +
	"tank_stagger = 0\n" +
	"\n" +
	"push_strength = 0 // extra push for special infected that stumble, try 260\n" +
	"log = 0 // 1 = write every punch and drop to the console\n";

::Ry21DropFists.readSettings <- function(text, areDefaults)
{
	foreach (line in split(text, "\r\n"))
	{
		local note = line.find("//");
		if (note != null)
			line = line.slice(0, note);
		local parts = split(line, "=");
		if (parts.len() != 2)
			continue;
		local name = strip(parts[0]);
		if (!areDefaults && !(name in ::Ry21DropFists.settings))
			continue;
		try
		{
			local value = strip(parts[1]).tofloat();
			if (value >= 0)
				::Ry21DropFists.settings[name] <- value;
		}
		catch (error)
		{
			printl("[RY21] " + ::Ry21DropFists.settingsFile + ": " + name + " is not a number, using the default");
		}
	}
}

::Ry21DropFists.loadSettings <- function()
{
	::Ry21DropFists.settings = {};
	::Ry21DropFists.readSettings(::Ry21DropFists.defaultSettings, true);
	local text = FileToString(::Ry21DropFists.settingsFile);
	if (text == null || text == "")
		StringToFile(::Ry21DropFists.settingsFile, ::Ry21DropFists.defaultSettings);
	else
		::Ry21DropFists.readSettings(text, false);
}

::Ry21DropFists.log <- function(text)
{
	if (::Ry21DropFists.settings.log > 0)
		printl("[RY21] " + text);
}
