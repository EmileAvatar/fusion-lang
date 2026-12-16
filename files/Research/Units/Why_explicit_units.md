# Why a value's unit is explicit (72.11, D.355)

The reason Fusion makes a unit part of a value's type, and why a value in another unit is never converted unless the
project says so (`[units] convert = "error"`, the default): two systems that each "know" their unit, and a hand-off
between them that nobody checked. Two real cases (the user, 2026-12-16; the summaries by ChatGPT - Rule 3c, input).

#### 1. NASA Mars Climate Orbiter (1999)
NASA lost the Mars Climate Orbiter because two software systems used different units of measurement. One system
supplied thruster impulse values in **pound-force seconds (lbf s)**, while the receiving navigation software expected
**newton-seconds (N s)**. The values were interpreted without the required conversion, causing incorrect trajectory
calculations. The spacecraft was lost during its Mars arrival. Software interfaces must explicitly define units and
never assume that two systems use the same measurement standard.

In Fusion: the interface declares `double<Units.Impulse<Ns>> impulse`; a value in `lbfs` is a compile error, never a
silent number - it must be converted by hand (`impulse = given.to(Ns)`).

#### 2. Air Canada Flight 143 - the Gimli Glider (1983)
An Air Canada Boeing 767 ran out of fuel in flight because of an incorrect fuel calculation. The fuel quantity was
measured in **litres**, but the calculation needed fuel mass in **kilograms**; a wrong conversion factor (pounds per
litre instead of kilograms per litre) left the aircraft with roughly half the fuel the crew believed it had. The pilots
glided it to an emergency landing at Gimli, Manitoba. Converting between volume and mass needs the fuel's density -
not a factor between measurement systems.

In Fusion: `Units.Volume` and `Units.Mass` are different kinds - `double<Units.Mass<kg>> fuel = 22300<L>` is always a
compile error, whatever the setting; going from one to the other is a calculation the code writes, with the density
named (combined units, later).

#### What this means for the design
- The unit is written where the data is declared - `double<Units.Distance<km>> range` - so everybody sees it
- Another unit of the same kind into a fixed unit is an error by default; converting is written by hand (`.to(km)`);
  a project may switch `[units] convert = "auto"` where it wants that
- Another kind is always an error - no setting turns it off
