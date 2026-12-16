# Fusion Units DSL

## Science, Engineering and Language Design Brief

**Document type:** Research and implementation brief\
**Project:** Fusion programming language\
**Proposed module:** `Units`\
**Status:** Design proposal --- not a final language specification\
**Prepared:** 16 December 2026

------------------------------------------------------------------------

## 1. Executive summary

Fusion's `Units` module should provide a strongly typed, extensible
vocabulary for physical, scientific, engineering, computing and
domain-specific measurements.

The proposed surface syntax is:

``` fusion
double<Units.Distance> length
double<Units.Time> duration
double<Units.Mass> mass
double<Units.Temperature> temperature
double<Units.Speed> velocity
double<Units.Memory> allocated
```

A value may optionally carry an explicit unit:

``` fusion
double<Units.Distance> length = 12.5<m>
double<Units.Distance> range = 3.2<km>
```

The key architectural fact for Fusion is that **enums can be extended**.
The unit categories should therefore be independently extensible. A core
library can define `Units.Distance`, while astronomy, game development,
robotics, manufacturing or another package can extend that specific enum
without editing the core library.

The design should distinguish four concepts:

1.  **Quantity kind / dimension** --- what is being measured, such as
    length, time, mass or energy.
2.  **Unit** --- the measurement scale, such as metre, kilometre, second
    or hour.
3.  **Quantity value** --- a numeric magnitude paired with a unit.
4.  **Unit expression** --- a composition such as `m/s`, `kg·m/s²` or
    `J/(kg·K)`.

An enum category is a useful language-facing grouping, but it is not by
itself a complete dimensional model. For reliable conversions and
compile-time checking, each unit needs machine-readable metadata.

This brief provides a broad, standards-oriented catalogue. It is not
possible to list literally every unit ever used: scientific, historical,
local and industry-specific units are numerous, and compound units can
be generated indefinitely. The catalogue is intended as a strong
standard-library baseline with room for extensions.

## 2. Goals and non-goals

### 2.1 Goals

-   Provide readable, discoverable unit categories.
-   Make incompatible operations detectable where possible.
-   Support SI units as the default scientific foundation.
-   Include commonly used non-SI, imperial, US customary and specialist
    units.
-   Support unit conversion, formatting and parsing.
-   Support decimal and binary data-size conventions without conflating
    them.
-   Support derived units and compound unit expressions.
-   Allow each category enum to be extended independently.
-   Keep domain-specific units out of the language core.
-   Permit static metadata and efficient runtime conversion.

### 2.2 Non-goals

-   Hard-code every possible compound unit as an enum member.
-   Treat every unit with the same spelling as semantically identical.
-   Assume all conversions are simple multiplication.
-   Assume every quantity is safely represented by a floating-point
    number.
-   Make the compiler depend on a particular external unit database.
-   Claim that one catalogue can cover every historical or regional
    convention.

## 3. Scientific foundation

### 3.1 The International System of Units

The International System of Units (SI) is the recommended foundation for
scientific and engineering measurements. The modern SI is defined using
fixed values of seven defining constants. The familiar seven base units
remain central to expressing dimensions and derived units.

  Base quantity               SI base unit   Symbol
  --------------------------- -------------- --------
  Time                        second         `s`
  Length                      metre          `m`
  Mass                        kilogram       `kg`
  Electric current            ampere         `A`
  Thermodynamic temperature   kelvin         `K`
  Amount of substance         mole           `mol`
  Luminous intensity          candela        `cd`

The kilogram is the SI base unit of mass. Prefixes are attached to the
unit symbol, so the common mass progression is expressed from gram (`g`)
and kilogram (`kg`), while the base unit remains kilogram.

### 3.2 SI derived units

Derived units are combinations of base dimensions. Examples:

  Quantity          Unit                       Symbol   Base-unit expression
  ----------------- -------------------------- -------- ----------------------
  Area              square metre               `m²`     `m²`
  Volume            cubic metre                `m³`     `m³`
  Speed             metre per second           `m/s`    `m·s⁻¹`
  Acceleration      metre per second squared   `m/s²`   `m·s⁻²`
  Force             newton                     `N`      `kg·m·s⁻²`
  Pressure          pascal                     `Pa`     `kg·m⁻¹·s⁻²`
  Energy            joule                      `J`      `kg·m²·s⁻²`
  Power             watt                       `W`      `kg·m²·s⁻³`
  Electric charge   coulomb                    `C`      `A·s`
  Voltage           volt                       `V`      `kg·m²·s⁻³·A⁻¹`
  Resistance        ohm                        `Ω`      `kg·m²·s⁻³·A⁻²`
  Frequency         hertz                      `Hz`     `s⁻¹`

A unit system should represent these dimensions independently of the
chosen display unit. For example, `N`, `kg·m/s²` and `lbf` are different
units of the same physical quantity (force), with different scale
factors.

### 3.3 SI prefixes

Prefixes are scale factors, not separate physical dimensions.

    Factor Prefix   Symbol
  -------- -------- --------
      10³⁰ quetta   `Q`
      10²⁷ ronna    `R`
      10²⁴ yotta    `Y`
      10²¹ zetta    `Z`
      10¹⁸ exa      `E`
      10¹⁵ peta     `P`
      10¹² tera     `T`
       10⁹ giga     `G`
       10⁶ mega     `M`
       10³ kilo     `k`
       10² hecto    `h`
       10¹ deca     `da`
      10⁻¹ deci     `d`
      10⁻² centi    `c`
      10⁻³ milli    `m`
      10⁻⁶ micro    `µ`
      10⁻⁹ nano     `n`
     10⁻¹² pico     `p`
     10⁻¹⁵ femto    `f`
     10⁻¹⁸ atto     `a`
     10⁻²¹ zepto    `z`
     10⁻²⁴ yocto    `y`
     10⁻²⁷ ronto    `r`
     10⁻³⁰ quecto   `q`

Prefix symbols are case-sensitive: `m` means milli, while `M` means
mega. The prefix system should be applied only where the unit's rules
permit it. Some units have conventional restrictions or special
spellings.

### 3.4 Binary prefixes for information storage

Decimal SI prefixes and binary IEC prefixes must not be mixed.

  Unit    Meaning                    Exact bytes
  ------- ---------- ---------------------------
  `B`     byte                                 1
  `kB`    kilobyte                         1,000
  `MB`    megabyte                     1,000,000
  `GB`    gigabyte                 1,000,000,000
  `TB`    terabyte             1,000,000,000,000
  `KiB`   kibibyte                         1,024
  `MiB`   mebibyte                     1,048,576
  `GiB`   gibibyte                 1,073,741,824
  `TiB`   tebibyte             1,099,511,627,776
  `PiB`   pebibyte         1,125,899,906,842,624
  `EiB`   exbibyte     1,152,921,504,606,846,976

`KB` is often used informally to mean 1024 bytes, but it is ambiguous
and should not be the canonical symbol in a strict scientific library.
Prefer `kB` for 1000 bytes and `KiB` for 1024 bytes.

## 4. Proposed Fusion surface model

### 4.1 Category-oriented declarations

The initial user-facing model can look like this:

``` fusion
Enum Units {
    Distance ("nm", "µm", "mm", "cm", "m", "km")
    Time ("ns", "µs", "ms", "s", "min", "h", "d")
    Mass ("mg", "g", "kg", "t")
    Temperature ("K", "°C", "°F")
    Speed ("m/s", "km/h", "mph")
    Memory ("B", "kB", "MB", "GB", "KiB", "MiB", "GiB")
}
```

This is illustrative syntax, not a commitment about the final enum
grammar. The important part is that categories are distinct and can be
extended.

### 4.2 Independent enum extension

Because Fusion enums can be extended, prefer extension at the narrowest
relevant category.

Illustrative design:

``` fusion
// Core Units library
Enum Units.Distance {
    "nm", "µm", "mm", "cm", "m", "km"
}

// Astronomy library
Extend Units.Distance {
    "au", "ly", "pc", "kpc", "Mpc"
}

// Surveying library
Extend Units.Distance {
    "ft", "yd", "mi", "nmi", "fathom"
}
```

If Fusion's actual extension syntax differs, preserve the semantics: an
extension adds members to `Units.Distance`, not to every unit category.

Recommended extension rules:

-   An extension must name the exact enum being extended.
-   Existing members cannot silently change meaning.
-   A symbol collision with a different definition must be rejected or
    explicitly namespaced.
-   Extensions should carry metadata, not only a text symbol.
-   A package should be able to add a unit without modifying Fusion
    core.
-   Extension ordering must not change unit identity.
-   Removing or redefining a public unit should be a breaking change.
-   The compiler should be able to report which package contributed a
    unit.

### 4.3 Suggested package boundaries

``` text
Fusion
  - Core
    - Units
      - Base dimensions
      - Common SI units
      - Standard prefixes
      - Common derived units
      - Conversion engine

  - Extensions
    - Units.Astronomy
    - Units.Chemistry
    - Units.Electrical
    - Units.Geospatial
    - Units.Manufacturing
    - Units.Medicine
    - Units.Robotics
    - Units.GameDevelopment
    - Units.Computing
    - Units.Imperial
    - Units.Historical
```

The categories should remain usable without importing every extension.

## 5. Recommended unit catalogue

The following catalogue is a broad starting point. The symbols are
conventional examples; a production implementation should verify exact
spelling, capitalization, applicability and conversion definitions
against the chosen standards and domain references.

### 5.1 SI base quantities

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `Distance`              Length                  `m`, `km`, `cm`, `mm`,
                                                  `µm`, `nm`, `pm`

  `Time`                  Time                    `s`, `ms`, `µs`, `ns`,
                                                  `min`, `h`, `d`

  `Mass`                  Mass                    `kg`, `g`, `mg`, `µg`,
                                                  `t`, `Da`

  `ElectricCurrent`       Electric current        `A`, `mA`, `µA`, `kA`

  `Temperature`           Thermodynamic           `K`, `mK`, `µK`
                          temperature             

  `AmountOfSubstance`     Amount of substance     `mol`, `mmol`, `µmol`,
                                                  `kmol`

  `LuminousIntensity`     Luminous intensity      `cd`, `mcd`, `kcd`
  -----------------------------------------------------------------------

### 5.2 Geometry and spatial measurement

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `Area`                  Area                    `m²`, `km²`, `cm²`,
                                                  `mm²`, `ha`, `ac`,
                                                  `ft²`, `in²`

  `Volume`                Volume                  `m³`, `cm³`, `mm³`,
                                                  `L`, `mL`, `kL`, `gal`,
                                                  `qt`, `pt`, `cup`,
                                                  `fl oz`

  `Angle`                 Plane angle             `rad`, `mrad`, `µrad`,
                                                  `°`, `′`, `″`, `rev`,
                                                  `turn`

  `SolidAngle`            Solid angle             `sr`

  `Curvature`             Curvature               `m⁻¹`, `1/m`

  `Wavenumber`            Spatial frequency       `m⁻¹`, `cm⁻¹`

  `SpatialFrequency`      Cycles per distance     `cycles/m`,
                                                  `cycles/mm`, `lp/mm`
  -----------------------------------------------------------------------

### 5.3 Kinematics and mechanics

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `Speed`                 Linear speed            `m/s`, `km/h`, `km/s`,
                                                  `cm/s`, `ft/s`, `mph`,
                                                  `kn`

  `Acceleration`          Linear acceleration     `m/s²`, `cm/s²`, `Gal`,
                                                  `g₀`

  `Jerk`                  Rate of acceleration    `m/s³`
                          change                  

  `Snap`                  Fourth derivative of    `m/s⁴`
                          position                

  `AngularVelocity`       Angular speed           `rad/s`, `°/s`, `rpm`,
                                                  `rev/s`

  `AngularAcceleration`   Angular acceleration    `rad/s²`, `°/s²`

  `Force`                 Force                   `N`, `kN`, `MN`, `mN`,
                                                  `µN`, `lbf`, `kgf`

  `Torque`                Turning moment          `N·m`, `kN·m`,
                                                  `lbf·ft`, `lbf·in`

  `Momentum`              Linear momentum         `kg·m/s`, `g·cm/s`

  `AngularMomentum`       Angular momentum        `kg·m²/s`, `J·s`

  `Impulse`               Force integrated over   `N·s`
                          time                    

  `Pressure`              Pressure / stress       `Pa`, `kPa`, `MPa`,
                                                  `GPa`, `bar`, `mbar`,
                                                  `atm`, `torr`, `mmHg`,
                                                  `psi`

  `Density`               Mass density            `kg/m³`, `g/cm³`,
                                                  `g/L`, `lb/ft³`

  `LinearDensity`         Mass per length         `kg/m`, `g/m`, `tex`,
                                                  `denier`

  `SurfaceDensity`        Mass per area           `kg/m²`, `g/m²`

  `Frequency`             Repetition rate         `Hz`, `kHz`, `MHz`,
                                                  `GHz`, `THz`

  `RotationalFrequency`   Rotational rate         `rpm`, `rps`, `rad/s`

  `MomentOfInertia`       Rotational inertia      `kg·m²`

  `SpringConstant`        Stiffness               `N/m`

  `DampingCoefficient`    Translational damping   `N·s/m`

  `DynamicViscosity`      Dynamic viscosity       `Pa·s`, `mPa·s`, `P`,
                                                  `cP`

  `KinematicViscosity`    Kinematic viscosity     `m²/s`, `St`, `cSt`

  `SurfaceTension`        Surface tension         `N/m`, `mN/m`, `dyn/cm`

  `Compressibility`       Compressibility         `Pa⁻¹`

  `Strain`                Relative deformation    `1`, `%`, `µε`

  `Stress`                Mechanical stress       `Pa`, `MPa`, `GPa`,
                                                  `psi`

  `Modulus`               Elastic modulus         `Pa`, `MPa`, `GPa`
  -----------------------------------------------------------------------

### 5.4 Energy, work and thermodynamics

  ---------------------------------------------------------------------------
  Fusion category             Quantity                Common unit symbols
  --------------------------- ----------------------- -----------------------
  `Energy`                    Energy / work           `J`, `kJ`, `MJ`, `GJ`,
                                                      `Wh`, `kWh`, `MWh`,
                                                      `eV`, `keV`, `MeV`,
                                                      `GeV`, `cal`, `kcal`,
                                                      `BTU`

  `Power`                     Power                   `W`, `mW`, `kW`, `MW`,
                                                      `GW`, `TW`, `hp`

  `Heat`                      Heat transfer amount    `J`, `kJ`, `cal`, `BTU`

  `HeatCapacity`              Heat capacity           `J/K`, `kJ/K`

  `SpecificHeatCapacity`      Specific heat capacity  `J/(kg·K)`, `kJ/(kg·K)`

  `MolarHeatCapacity`         Molar heat capacity     `J/(mol·K)`

  `Entropy`                   Entropy                 `J/K`, `kJ/K`

  `SpecificEntropy`           Specific entropy        `J/(kg·K)`

  `MolarEntropy`              Molar entropy           `J/(mol·K)`

  `ThermalConductivity`       Thermal conductivity    `W/(m·K)`

  `ThermalResistance`         Thermal resistance      `K/W`

  `ThermalResistivity`        Thermal resistivity     `m·K/W`

  `HeatFlux`                  Heat flux density       `W/m²`, `kW/m²`

  `HeatTransferCoefficient`   Heat transfer           `W/(m²·K)`
                              coefficient             

  `SpecificEnergy`            Energy per mass         `J/kg`, `kJ/kg`,
                                                      `MJ/kg`

  `SpecificVolume`            Volume per mass         `m³/kg`, `L/kg`

  `ThermalExpansion`          Thermal expansion       `K⁻¹`
                              coefficient             

  `FuelConsumption`           Vehicle fuel            `L/100 km`, `km/L`,
                              consumption             `mpg`
  ---------------------------------------------------------------------------

### 5.5 Fluid mechanics and flow

  -------------------------------------------------------------------------
  Fusion category           Quantity                Common unit symbols
  ------------------------- ----------------------- -----------------------
  `VolumetricFlowRate`      Volume per time         `m³/s`, `m³/h`, `L/s`,
                                                    `L/min`, `mL/min`,
                                                    `gal/min`

  `MassFlowRate`            Mass per time           `kg/s`, `kg/h`, `g/s`,
                                                    `t/h`

  `MolarFlowRate`           Amount per time         `mol/s`, `mol/min`,
                                                    `kmol/h`

  `FlowVelocity`            Fluid velocity          `m/s`, `cm/s`, `ft/s`

  `PressureGradient`        Pressure per distance   `Pa/m`, `kPa/m`

  `KinematicPressure`       Pressure-like           Domain-specific; define
                            specialized quantities  only with a precise
                                                    physical meaning

  `Permeability`            Material permeability   `m²`, `D`, `mD`

  `HydraulicConductivity`   Hydraulic conductivity  `m/s`, `cm/s`

  `Head`                    Hydraulic head          `m`, `ft`

  `ReynoldsNumber`          Flow regime indicator   `1` (dimensionless)
  -------------------------------------------------------------------------

### 5.6 Electricity and electronics

  -------------------------------------------------------------------------
  Fusion category           Quantity                Common unit symbols
  ------------------------- ----------------------- -----------------------
  `ElectricCharge`          Electric charge         `C`, `mC`, `µC`, `nC`,
                                                    `pC`, `Ah`, `mAh`

  `Voltage`                 Electric potential      `V`, `mV`, `µV`, `kV`,
                            difference              `MV`

  `Resistance`              Electrical resistance   `Ω`, `mΩ`, `kΩ`, `MΩ`,
                                                    `GΩ`

  `Conductance`             Electrical conductance  `S`, `mS`, `µS`, `kS`

  `Resistivity`             Electrical resistivity  `Ω·m`, `Ω·cm`

  `Conductivity`            Electrical conductivity `S/m`, `mS/cm`

  `Capacitance`             Capacitance             `F`, `mF`, `µF`, `nF`,
                                                    `pF`

  `Inductance`              Inductance              `H`, `mH`, `µH`, `nH`

  `Impedance`               AC impedance            `Ω`, `mΩ`, `kΩ`, `MΩ`

  `Reactance`               Electrical reactance    `Ω`

  `Admittance`              Electrical admittance   `S`

  `ElectricFieldStrength`   Electric field strength `V/m`, `kV/m`

  `CurrentDensity`          Current per area        `A/m²`, `A/cm²`

  `ElectricFluxDensity`     Electric displacement   `C/m²`

  `MagneticFlux`            Magnetic flux           `Wb`, `mWb`, `µWb`

  `MagneticFluxDensity`     Magnetic flux density   `T`, `mT`, `µT`, `nT`,
                                                    `G`

  `MagneticFieldStrength`   Magnetic field strength `A/m`, `kA/m`, `Oe`

  `ElectricalPower`         Electrical power        `W`, `kW`, `MW`, `VA`,
                                                    `kVA`, `MVA`, `var`,
                                                    `kvar`

  `PowerFactor`             Ratio of real to        `1`
                            apparent power          

  `ElectricEnergy`          Electrical energy       `J`, `Wh`, `kWh`, `MWh`

  `Frequency`               Electrical frequency    `Hz`, `kHz`, `MHz`,
                                                    `GHz`

  `Phase`                   Phase angle             `rad`, `°`
  -------------------------------------------------------------------------

Do not assume `W`, `VA` and `var` are interchangeable. They describe
different electrical power quantities (real, apparent and reactive
power).

### 5.7 Waves, acoustics and signal processing

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `Wavelength`            Wavelength              `m`, `cm`, `mm`, `µm`,
                                                  `nm`, `pm`

  `Frequency`             Wave frequency          `Hz`, `kHz`, `MHz`,
                                                  `GHz`, `THz`

  `WaveNumber`            Angular or spatial wave `rad/m`, `m⁻¹`, `cm⁻¹`
                          number                  

  `Phase`                 Phase angle             `rad`, `°`

  `SoundPressure`         Acoustic pressure       `Pa`, `µPa`

  `SoundPressureLevel`    Sound pressure level    `dB`, `dB SPL`

  `SoundPower`            Acoustic power          `W`, `pW`

  `SoundPowerLevel`       Sound power level       `dB`

  `SoundIntensity`        Acoustic intensity      `W/m²`

  `SoundIntensityLevel`   Sound intensity level   `dB`

  `SoundExposure`         Integrated acoustic     `Pa²·s`
                          exposure                

  `LoudnessLevel`         Perceived loudness      `phon`
                          level                   

  `Loudness`              Perceived loudness      `sone`

  `SignalLevel`           Signal level /          `dB`, `dBm`, `dBW`,
                          logarithmic ratio       `dBV`, `dBu`

  `SamplingRate`          Samples per second      `Sa/s`, `kSa/s`,
                                                  `MSa/s`, `GS/s`

  `BitRate`               Bits per second         `bit/s`, `kbit/s`,
                                                  `Mbit/s`, `Gbit/s`

  `SymbolRate`            Symbols per second      `Bd`, `kBd`, `MBd`
  -----------------------------------------------------------------------

Logarithmic units need reference information. For example, `dBm` is
referenced to 1 mW, while plain `dB` is a ratio. A generic decibel value
is not always convertible to a linear unit without its reference
quantity.

### 5.8 Computing and digital systems

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `Memory`                Digital storage         `bit`, `B`, `kB`, `MB`,
                          capacity                `GB`, `TB`, `KiB`,
                                                  `MiB`, `GiB`, `TiB`

  `DataRate`              Data transfer rate      `bit/s`, `kbit/s`,
                                                  `Mbit/s`, `Gbit/s`,
                                                  `B/s`, `MB/s`, `MiB/s`

  `Latency`               Delay                   `ns`, `µs`, `ms`, `s`

  `ClockRate`             Clock cycles per second `Hz`, `kHz`, `MHz`,
                                                  `GHz`

  `InstructionRate`       Instructions per second `IPS`, `KIPS`, `MIPS`,
                                                  `GIPS`

  `OperationsRate`        Operations per second   `OPS`, `kOPS`, `MOPS`,
                                                  `GOPS`, `TOPS`

  `FrameRate`             Frames per second       `fps`

  `PixelCount`            Number of pixels        `px`, `kpx`, `Mpx`

  `PixelDensity`          Pixels per length       `ppi`, `dpi`, `px/cm`,
                                                  `px/m`

  `StorageIOPS`           Input/output operations `IOPS`, `kIOPS`
                          per second              

  `NetworkPacketRate`     Packets per second      `packet/s`, `pps`

  `CPUUtilization`        Fraction of capacity    `1`, `%`

  `GPUUtilization`        Fraction of capacity    `1`, `%`

  `MemoryBandwidth`       Memory transfer rate    `B/s`, `GB/s`, `GiB/s`
  -----------------------------------------------------------------------

`bit` and `B` must remain distinct. A byte is conventionally eight bits
in modern computing contexts, but the implementation should make that
assumption explicit in its data model.

### 5.9 Chemistry and molecular science

  --------------------------------------------------------------------------
  Fusion category            Quantity                Common unit symbols
  -------------------------- ----------------------- -----------------------
  `Concentration`            Amount concentration    `mol/m³`, `mol/L`,
                                                     `mmol/L`, `µmol/L`

  `MassConcentration`        Mass per volume         `kg/m³`, `g/L`, `mg/L`,
                                                     `µg/mL`

  `MolarMass`                Mass per amount         `kg/mol`, `g/mol`

  `MolarVolume`              Volume per amount       `m³/mol`, `L/mol`

  `MolarEnergy`              Energy per amount       `J/mol`, `kJ/mol`

  `MolarEntropy`             Entropy per amount      `J/(mol·K)`

  `CatalyticActivity`        Catalytic activity      `kat`, `mkat`, `µkat`,
                                                     `U`

  `CatalyticConcentration`   Catalytic activity per  `kat/m³`, `U/L`
                             volume                  

  `PH`                       Acidity measure         `pH` (dimensionless
                                                     logarithmic quantity)

  `OsmoticPressure`          Osmotic pressure        `Pa`, `kPa`, `bar`

  `Osmolarity`               Osmoles per volume      `osmol/L`, `mOsm/L`

  `Osmolality`               Osmoles per mass        `osmol/kg`, `mOsm/kg`

  `IsotopeMass`              Atomic / molecular mass `Da`, `u`

  `MolecularCount`           Count of entities       `1` (count)

  `RadioactiveActivity`      Decays per second       `Bq`, `kBq`, `MBq`,
                                                     `GBq`, `Ci`
  --------------------------------------------------------------------------

pH is logarithmic and depends on a defined chemical convention. It
should not be treated as a normal linear unit conversion.

### 5.10 Optics, photometry and radiation

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `LuminousFlux`          Visible luminous flux   `lm`, `klm`

  `Illuminance`           Luminous flux per area  `lx`, `klx`

  `Luminance`             Luminous intensity per  `cd/m²`, `nit`
                          area per solid angle    

  `LuminousExposure`      Illuminance integrated  `lx·s`
                          over time               

  `LuminousEfficacy`      Luminous flux per power `lm/W`

  `RadiantEnergy`         Radiant energy          `J`

  `RadiantPower`          Radiant flux            `W`

  `Irradiance`            Radiant power per area  `W/m²`

  `RadiantExposure`       Radiant energy per area `J/m²`

  `Radiance`              Radiant intensity per   `W/(m²·sr)`
                          projected area          

  `RefractiveIndex`       Refractive index        `1`

  `OpticalPower`          Lens power              `m⁻¹`, dioptre (`D`)

  `RadioactiveActivity`   Activity                `Bq`, `kBq`, `MBq`,
                                                  `GBq`, `Ci`

  `AbsorbedDose`          Absorbed radiation dose `Gy`, `mGy`, `µGy`,
                                                  `rad`

  `DoseEquivalent`        Equivalent dose         `Sv`, `mSv`, `µSv`,
                                                  `rem`

  `Exposure`              Radiation exposure      `C/kg`, `R`

  `ParticleFluence`       Particles per area      `m⁻²`, `cm⁻²`

  `DoseRate`              Dose per time           `Gy/s`, `mGy/h`, `Sv/h`
  -----------------------------------------------------------------------

### 5.11 Earth science, geospatial and surveying

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `Distance`              Ground / map distance   `m`, `km`, `ft`, `mi`,
                                                  `nmi`

  `Area`                  Land area               `m²`, `km²`, `ha`, `ac`

  `Elevation`             Height relative to a    `m`, `ft`
                          datum                   

  `Depth`                 Depth                   `m`, `km`, `ft`,
                                                  `fathom`

  `Rainfall`              Precipitation depth     `mm`, `cm`, `in`

  `PrecipitationRate`     Rainfall rate           `mm/h`, `in/h`

  `WindSpeed`             Wind speed              `m/s`, `km/h`, `kn`,
                                                  `mph`

  `WindDirection`         Direction               `°`, `rad`

  `SeismicMagnitude`      Magnitude scale         Scale-specific, not a
                                                  simple physical unit

  `SeismicIntensity`      Intensity scale         Scale-specific

  `Gravity`               Gravitational           `m/s²`, `Gal`, `mGal`
                          acceleration            

  `MagneticField`         Geomagnetic field       `nT`, `µT`, `T`

  `Geopotential`          Geopotential            `m²/s²`

  `HydraulicHead`         Hydraulic head          `m`, `ft`

  `Salinity`              Salinity / mass         `1`, `g/kg`, `PSU`
                          fraction                (scale convention)
  -----------------------------------------------------------------------

Coordinates such as latitude and longitude are angles, but geographic
coordinates also require a coordinate reference system, datum and axis
convention. A unit alone is not enough to define a location.

### 5.12 Astronomy and space science

  -----------------------------------------------------------------------
  Fusion category         Quantity                Common unit symbols
  ----------------------- ----------------------- -----------------------
  `Distance`              Astronomical distance   `au`, `ly`, `pc`,
                                                  `kpc`, `Mpc`, `Gpc`

  `Time`                  Time scales             `s`, `d`, `yr`,
                                                  `Julian year`

  `Mass`                  Astronomical mass       `kg`, `M☉`, `M⊕`, `MJ`

  `Luminosity`            Radiated power          `W`, `L☉`

  `ApparentMagnitude`     Apparent brightness     `mag`
                          scale                   

  `AbsoluteMagnitude`     Intrinsic brightness    `mag`
                          scale                   

  `AngularSize`           Apparent angular size   `rad`, `°`, `arcmin`,
                                                  `arcsec`, `mas`

  `Redshift`              Spectral shift          `1`

  `RadiantFlux`           Energy per time         `W`

  `OrbitalPeriod`         Orbital period          `s`, `h`, `d`, `yr`

  `OrbitalVelocity`       Orbital speed           `m/s`, `km/s`

  `EscapeVelocity`        Escape speed            `m/s`, `km/s`
  -----------------------------------------------------------------------

Astronomical units such as solar mass and solar luminosity require
defined conventional values and should be stored as named constants or
reference units, not treated as SI prefixes.

### 5.13 Agriculture, food and environmental measurements

  ------------------------------------------------------------------------------
  Fusion category                Quantity                Common unit symbols
  ------------------------------ ----------------------- -----------------------
  `Yield`                        Production per area     `kg/ha`, `t/ha`,
                                                         `bu/ac`

  `ApplicationRate`              Material applied per    `kg/ha`, `L/ha`
                                 area                    

  `IrrigationRate`               Water depth / area      `mm`, `mm/h`, `m³/ha`
                                 application             

  `MoistureContent`              Moisture fraction       `1`, `%`

  `WaterFlow`                    Water volume per time   `L/s`, `m³/h`

  `WaterPotential`               Water potential         `Pa`, `kPa`, `MPa`

  `Temperature`                  Ambient / product       `°C`, `K`, `°F`
                                 temperature             

  `EnergyContent`                Food / fuel energy      `J`, `kJ`, `cal`,
                                                         `kcal`

  `NutrientConcentration`        Nutrient per mass or    `mg/kg`, `mg/L`, `g/kg`
                                 volume                  

  `PartsPerMillion`              Trace concentration     `ppm`

  `PartsPerBillion`              Trace concentration     `ppb`

  `CarbonDioxideConcentration`   Gas fraction            `ppm`, `ppb`, `%`

  `AirQualityIndex`              Index score             Scale-specific, not a
                                                         physical unit
  ------------------------------------------------------------------------------

### 5.14 Medical and biological measurements

This section is a catalogue of measurement concepts, not medical
guidance. Units may be governed by clinical conventions and should be
imported from a validated domain package.

  Fusion category          Quantity                      Common unit symbols
  ------------------------ ----------------------------- ---------------------------------
  `HeartRate`              Beats per time                `bpm`, `Hz`
  `RespiratoryRate`        Breaths per time              `breath/min`
  `BloodPressure`          Pressure                      `Pa`, `kPa`, `mmHg`
  `GlucoseConcentration`   Glucose concentration         `mmol/L`, `mg/dL`
  `MassConcentration`      Mass concentration            `g/L`, `mg/L`, `mg/dL`
  `Volume`                 Fluid volume                  `L`, `mL`, `µL`
  `FlowRate`               Fluid flow                    `mL/min`, `L/min`
  `BodyTemperature`        Temperature                   `°C`, `K`, `°F`
  `OxygenSaturation`       Saturation fraction           `1`, `%`
  `Dose`                   Administered amount           Substance- and context-specific
  `DoseRate`               Amount per time               Substance- and context-specific
  `CellCount`              Number concentration          `1/L`, `cells/µL`
  `ViralLoad`              Count or mass concentration   Assay-specific
  `EnzymeActivity`         Enzyme activity               `U`, `kat`, `U/L`
  `Osmolality`             Osmoles per mass              `mOsm/kg`

Do not create a generic conversion between units merely because their
symbols look similar. For example, `mg` is a mass, while `mg/dL` is a
mass concentration.

### 5.15 Manufacturing, materials and textiles

  -------------------------------------------------------------------------
  Fusion category           Quantity                Common unit symbols
  ------------------------- ----------------------- -----------------------
  `Hardness`                Material hardness       Scale-specific: `HBW`,
                                                    `HV`, `HRC`

  `TensileStrength`         Tensile stress at       `Pa`, `MPa`, `GPa`,
                            failure                 `psi`

  `YieldStrength`           Yield stress            `Pa`, `MPa`, `GPa`,
                                                    `psi`

  `ElasticModulus`          Elastic modulus         `Pa`, `MPa`, `GPa`

  `SurfaceRoughness`        Surface texture         `nm`, `µm`, `µin`
                            amplitude               

  `Tolerance`               Dimensional deviation   `mm`, `µm`, `in`

  `ThreadPitch`             Thread spacing          `mm`, `TPI`

  `WireGauge`               Wire size designation   Gauge system; not a
                                                    simple unit

  `SheetThickness`          Thickness               `mm`, `µm`, `in`, `mil`

  `CoatingThickness`        Coating thickness       `nm`, `µm`, `mm`

  `TextileLinearDensity`    Linear mass density     `tex`, `dtex`, `denier`

  `PaperWeight`             Grammage                `g/m²`, `gsm`

  `ProductionRate`          Items per time          `item/s`, `item/min`,
                                                    `item/h`

  `CycleTime`               Time per cycle          `ms`, `s`, `min`

  `VibrationFrequency`      Vibration frequency     `Hz`, `kHz`

  `VibrationVelocity`       Vibration velocity      `mm/s`, `m/s`

  `VibrationAcceleration`   Vibration acceleration  `m/s²`, `g₀`
  -------------------------------------------------------------------------

Hardness scales and wire-gauge systems are not ordinary linear units.
They need named scale definitions and domain-specific conversion rules.

### 5.16 Transport and navigation

  Fusion category     Quantity                 Common unit symbols
  ------------------- ------------------------ ----------------------------
  `Speed`             Vehicle / vessel speed   `m/s`, `km/h`, `mph`, `kn`
  `Distance`          Travel distance          `m`, `km`, `mi`, `nmi`
  `FuelConsumption`   Fuel economy             `L/100 km`, `km/L`, `mpg`
  `FuelVolume`        Fuel volume              `L`, `gal`, `m³`
  `PayloadMass`       Payload mass             `kg`, `t`, `lb`
  `VehiclePower`      Engine / motor power     `W`, `kW`, `hp`
  `Acceleration`      Vehicle acceleration     `m/s²`, `g₀`
  `AngularVelocity`   Rotation rate            `rpm`, `rad/s`
  `Altitude`          Height                   `m`, `ft`
  `Airspeed`          Speed through air        `m/s`, `km/h`, `kn`

## 6. Units that are dimensionless or scale-based

Not every measurement is a physical dimension. Some are ratios, counts,
indices or named scales.

Recommended additional categories:

  -----------------------------------------------------------------------
  Category                Examples                Important note
  ----------------------- ----------------------- -----------------------
  `Dimensionless`         `1`                     General unit one

  `Percentage`            `%`                     Ratio multiplied by 100

  `Permille`              `‰`                     Ratio multiplied by
                                                  1000

  `PartsPerMillion`       `ppm`                   Context must define
                                                  mass, volume or amount
                                                  fraction

  `PartsPerBillion`       `ppb`                   Context must define the
                                                  fraction

  `Ratio`                 `1`, `:1`               Numerator and
                                                  denominator must be
                                                  understood

  `Count`                 `count`, `item`,        Discrete quantity, not
                          `entity`                necessarily continuous

  `Probability`           `1`, `%`                Range and semantics
                                                  matter

  `Efficiency`            `1`, `%`                Often a ratio of output
                                                  to input

  `RefractiveIndex`       `1`                     Dimensionless but
                                                  physically meaningful

  `ReynoldsNumber`        `1`                     Dimensionless derived
                                                  quantity

  `MachNumber`            `1`                     Ratio of speed to local
                                                  sound speed

  `StrouhalNumber`        `1`                     Dimensionless flow
                                                  parameter

  `pH`                    `pH`                    Logarithmic scale

  `Decibel`               `dB`                    Logarithmic ratio;
                                                  reference may be
                                                  required

  `Magnitude`             `mag`                   Astronomy-specific
                                                  logarithmic scale

  `HardnessScale`         `HBW`, `HV`, `HRC`      Scale-specific and not
                                                  mutually
                                                  interchangeable
  -----------------------------------------------------------------------

A `Dimensionless` physical dimension does not imply that every
dimensionless quantity is semantically interchangeable. A probability,
refractive index and Mach number may all have dimension one, but should
not automatically be substituted for each other in every API.

## 7. Conversion model

### 7.1 Linear conversion

For ordinary multiplicative units, conversion can use a scale factor
relative to a canonical unit.

``` text
canonicalValue = inputValue × sourceScale
outputValue    = canonicalValue ÷ targetScale
```

Example:

``` text
1 km = 1000 m
2.5 km = 2500 m
```

### 7.2 Affine conversion

Some conversions require both a scale and an offset:

``` text
canonicalValue = inputValue × scale + offset
outputValue    = (canonicalValue - targetOffset) / targetScale
```

Temperature is the common example. Absolute temperature and temperature
intervals must be distinguished. Adding two absolute temperatures is not
generally a meaningful operation; subtracting them produces a
temperature interval.

### 7.3 Nonlinear and logarithmic conversions

Some units require specialized transformations:

-   pH is logarithmic.
-   Decibels are logarithmic and often require a reference.
-   Magnitude scales in astronomy are logarithmic.
-   Some empirical material scales use tables or formulas valid only
    over a defined range.

These should use conversion strategies or dedicated quantity types
rather than pretending all units are affine.

### 7.4 Compound units

Compound units can be constructed from base units:

``` text
m/s
m/s²
kg·m/s
kg·m/s²
J/(kg·K)
W/(m²·K)
```

The system should normalize a compound unit into a dimension vector and
a scale factor. It should not require an enum member for every possible
combination.

## 8. Dimensional analysis and type safety

Represent each physical dimension as exponents over the seven SI base
dimensions.

For example:

  -----------------------------------------------------------------------------------------
  Quantity          Length      Mass      Time   Current   Temperature    Amount   Luminous
  -------------- --------- --------- --------- --------- ------------- --------- ----------
  Distance               1         0         0         0             0         0          0

  Speed                  1         0        -1         0             0         0          0

  Acceleration           1         0        -2         0             0         0          0

  Force                  1         1        -2         0             0         0          0

  Energy                 2         1        -2         0             0         0          0

  Power                  2         1        -3         0             0         0          0

  Pressure              -1         1        -2         0             0         0          0

  Voltage                2         1        -3        -1             0         0          0

  Resistance             2         1        -3        -2             0         0          0
  -----------------------------------------------------------------------------------------

Expected compatibility rules:

-   Addition and subtraction require compatible dimensions and
    compatible quantity semantics.
-   Multiplication adds dimension exponents.
-   Division subtracts dimension exponents.
-   Raising a quantity to a power multiplies its exponents by that
    power.
-   Comparison requires compatible dimensions.
-   Conversion requires compatible dimensions and a valid conversion
    path.
-   Unit cancellation should be supported for compound expressions.
-   Affine and logarithmic units need additional operation restrictions.

Example:

``` fusion
double<Units.Distance> distance = 100<m>
double<Units.Time> duration = 10<s>

double<Units.Speed> speed = distance / duration
```

The result has dimension length divided by time. The compiler or type
system can infer `Units.Speed` if the language supports derived quantity
inference.

A mismatch should be rejected:

``` fusion
distance + duration // Invalid: length + time
```

## 9. Proposed metadata model

The enum member should identify a unit, but a registry should provide
its semantics.

A conceptual record:

``` fusion
UnitDefinition {
    Id
    Symbol
    DisplayName
    Category
    Dimension
    Scale
    Offset
    ConversionKind
    PrefixPolicy
    Standard
    Aliases
}
```

Suggested fields:

  Field              Purpose
  ------------------ -------------------------------------------------------
  `Id`               Stable machine-readable identity
  `Symbol`           Canonical display / source symbol
  `DisplayName`      Human-readable unit name
  `Category`         Enum category such as `Distance`
  `Dimension`        Seven-exponent dimension vector or equivalent
  `Scale`            Multiplicative conversion factor
  `Offset`           Affine offset, where applicable
  `ConversionKind`   Linear, affine, logarithmic, empirical or custom
  `PrefixPolicy`     Whether and how prefixes may be applied
  `Standard`         Source or convention defining the unit
  `Aliases`          Accepted alternative spellings
  `Precision`        Optional recommended display precision
  `Deprecated`       Whether the unit should be discouraged
  `ValidRange`       Optional domain of validity for empirical conversions

Do not use the display symbol as the sole identity. Two units may share
a symbol in different contexts, and symbols can be ambiguous across
standards.

## 10. Prefix handling

A useful design is to define prefix metadata once and generate valid
prefixed units where allowed.

Advantages:

-   Avoids manually listing `mm`, `µm`, `nm`, `km`, `Mm`, and so on for
    every compatible base unit.
-   Keeps the prefix rules consistent.
-   Reduces duplicated conversion data.
-   Makes future SI prefix additions easier to support.

However, do not blindly generate every prefix for every unit. Some
combinations are not conventional or are disallowed. The registry should
specify the prefix policy for each unit.

## 11. Extensibility strategy

### 11.1 Extend a specific enum

The core `Units.Distance` enum should contain the broadly useful units.
A specialist package can extend only that enum:

``` fusion
// Core library
Enum Units.Distance {
    "nm", "µm", "mm", "cm", "m", "km"
}

// Astronomy extension
Extend Units.Distance {
    "au", "ly", "pc"
}

// Imperial extension
Extend Units.Distance {
    "in", "ft", "yd", "mi", "nmi"
}
```

### 11.2 Extend categories with specialist units

Examples of possible packages:

  -----------------------------------------------------------------------
  Package                             Example enum extensions
  ----------------------------------- -----------------------------------
  `Units.Astronomy`                   `Distance`, `Mass`, `Luminosity`,
                                      `Time`

  `Units.Chemistry`                   `Concentration`, `MolarMass`,
                                      `MolarEnergy`

  `Units.Electrical`                  `Voltage`, `Resistance`,
                                      `Capacitance`, `Inductance`

  `Units.Geospatial`                  `Distance`, `Area`, `Angle`,
                                      `Elevation`

  `Units.Manufacturing`               `Hardness`, `Tolerance`,
                                      `SurfaceRoughness`

  `Units.Robotics`                    `AngularVelocity`, `Torque`,
                                      `Acceleration`

  `Units.GameDevelopment`             `Distance`, `Speed`, `Time`,
                                      `Angle`, `PixelCount`

  `Units.Computing`                   `Memory`, `DataRate`, `Latency`,
                                      `ClockRate`

  `Units.Historical`                  Historical and obsolete units,
                                      clearly marked
  -----------------------------------------------------------------------

### 11.3 Extension validation

The compiler or unit registry should validate:

-   Duplicate unit IDs.
-   Duplicate symbols within the same parsing namespace.
-   Conflicting conversion definitions.
-   Dimension mismatches.
-   Invalid prefix combinations.
-   Missing conversion metadata.
-   Ambiguous aliases.
-   Attempts to redefine a standard unit.
-   Dependencies on unavailable extensions.

A package may add a new unit, but should not silently redefine the
meaning of `m`, `s`, `kg` or another established unit.

## 12. Syntax and language integration questions

These are design decisions for the Fusion language team, not assumptions
that must be adopted immediately.

### 12.1 Generic quantity type

``` fusion
double<Units.Distance> distance
```

This declares the quantity's dimension/category. It does not necessarily
state the preferred display unit.

### 12.2 Unit literal

``` fusion
double<Units.Distance> distance = 12.5<m>
```

The literal has an explicit unit and can be converted to the variable's
canonical or declared unit.

### 12.3 Conversion syntax

Possible syntax:

``` fusion
double<Units.Distance> kilometres = Convert(distance, "km")
```

Or a typed target:

``` fusion
double<Units.Distance, "km"> distance
```

The latter is only an option if Fusion wants the storage/display unit to
be part of the type.

### 12.4 Derived quantity inference

``` fusion
double<Units.Distance> distance = 100<m>
double<Units.Time> time = 10<s>

var speed = distance / time
```

Expected inferred dimension: length/time.

### 12.5 Unit-aware formatting

``` fusion
Print($"{distance:km}")
Print($"{speed:m/s}")
```

Formatting should not change the stored physical value.

## 13. Important design distinctions

### 13.1 Category versus dimension

`Units.Distance` is a semantic category. Its dimension is length. The
unit `m` is one possible scale for that dimension.

A future Fusion implementation may need more than one semantic quantity
category for the same dimension. For example, torque and energy share
the same SI base dimensions but represent different physical concepts.
Dimensional compatibility alone cannot capture every semantic
distinction.

### 13.2 Unit versus quantity

A unit is not a measurement by itself.

-   `m` is a unit.
-   `12.5 m` is a quantity.
-   `Distance` is a quantity category.
-   `L/T` is a dimension expression for speed.

### 13.3 Temperature points versus temperature intervals

An absolute temperature such as `20 °C` is not interchangeable with a
temperature difference of `20 °C`. The difference between two Celsius
temperatures is an interval; the conversion scale for intervals does not
include the absolute offset.

### 13.4 Mass versus weight

Mass is measured in kilograms. Weight is a force and is measured in
newtons. Everyday language often uses "weight" to mean mass, but a
scientific type system should distinguish them.

### 13.5 Frequency versus angular frequency

Frequency is measured in hertz (`Hz`, cycles/s). Angular frequency is
measured in radians per second (`rad/s`). They are related by `ω = 2πf`,
not by treating the symbols as interchangeable.

### 13.6 Energy versus torque

Both have the same base dimensions and both may be written with `N·m`,
but energy and torque are different physical quantities. Their semantic
types should remain distinct even if the dimensional vector is the same.

## 14. Implementation roadmap

### Phase 1 --- Core foundations

-   Define the seven SI base dimensions.
-   Define the canonical unit metadata structure.
-   Implement linear conversions.
-   Add the seven SI base units and common derived units.
-   Define the initial category enums.
-   Establish case-sensitive symbol handling.

### Phase 2 --- Type system integration

-   Add typed quantity declarations.
-   Add unit literals.
-   Validate addition, subtraction and comparison.
-   Infer dimensions for multiplication and division.
-   Add conversion diagnostics.
-   Decide how semantic quantity kinds interact with dimensional
    equality.

### Phase 3 --- Conversion completeness

-   Add affine conversion support.
-   Add temperature interval semantics.
-   Add compound units.
-   Add prefix policies.
-   Add logarithmic and reference-based conversion strategies.
-   Add formatting and parsing.

### Phase 4 --- Extensibility

-   Support independent enum extensions.
-   Add package-provided unit metadata.
-   Add duplicate and conflict validation.
-   Add extension provenance.
-   Add domain packages.

### Phase 5 --- Advanced capabilities

-   Compile-time dimension algebra.
-   User-defined dimensions and units.
-   Rational scale factors where practical.
-   Arbitrary precision or exact conversion paths where required.
-   Unit-aware serialization.
-   Interoperability with UCUM or other unit-code systems.

## 15. Testing requirements

### 15.1 Conversion tests

-   `1 km` equals `1000 m`.
-   `1 h` equals `3600 s`.
-   `1 L` equals `0.001 m³`.
-   `1 ha` equals `10000 m²`.
-   `1 in` equals exactly `0.0254 m`.
-   `1 lb` uses the defined international avoirdupois pound conversion.
-   Celsius/Kelvin/Fahrenheit absolute conversions are correct.
-   Temperature interval conversions omit absolute offsets.
-   `1 kB` equals `1000 B`.
-   `1 KiB` equals `1024 B`.

### 15.2 Dimensional tests

-   Distance divided by time produces speed.
-   Speed multiplied by time produces distance.
-   Force multiplied by distance produces energy, subject to the
    physical meaning of the operation.
-   Pressure multiplied by area produces force.
-   Distance plus time is rejected.
-   Mass and force are not interchangeable.
-   Energy and torque are semantically distinguished.

### 15.3 Extension tests

-   A package can extend `Units.Distance`.
-   A package can extend `Units.Memory` without changing
    `Units.Distance`.
-   Duplicate symbols are diagnosed.
-   Existing standard definitions cannot be silently replaced.
-   Extension load order does not change unit identity.
-   Missing metadata is rejected.
-   Two packages can provide non-conflicting extensions to the same
    enum.

## 16. Recommended naming catalogue for the initial core

The following is a practical first-release category list. It is
deliberately smaller than the full catalogue above, so the core does not
become overloaded.

``` fusion
Enum Units {
    // SI base quantities
    Distance
    Time
    Mass
    ElectricCurrent
    Temperature
    AmountOfSubstance
    LuminousIntensity

    // Geometry
    Area
    Volume
    Angle
    SolidAngle

    // Mechanics
    Speed
    Acceleration
    AngularVelocity
    AngularAcceleration
    Force
    Torque
    Momentum
    Pressure
    Density
    Frequency
    DynamicViscosity
    KinematicViscosity

    // Energy and thermodynamics
    Energy
    Power
    HeatCapacity
    SpecificHeatCapacity
    Entropy
    ThermalConductivity
    HeatFlux

    // Electrical
    ElectricCharge
    Voltage
    Resistance
    Conductance
    Capacitance
    Inductance
    Impedance
    MagneticFlux
    MagneticFluxDensity
    MagneticFieldStrength

    // Computing
    Memory
    DataRate
    Latency
    ClockRate
    FrameRate
    PixelCount
    PixelDensity

    // Chemistry
    Concentration
    MassConcentration
    MolarMass
    MolarVolume
    MolarEnergy
    CatalyticActivity
    PH

    // Optics and radiation
    LuminousFlux
    Illuminance
    Luminance
    Irradiance
    RadioactiveActivity
    AbsorbedDose
    DoseEquivalent

    // Fluids and environment
    VolumetricFlowRate
    MassFlowRate
    WindSpeed
    Rainfall
    PrecipitationRate

    // Dimensionless and scale-based
    Dimensionless
    Percentage
    Ratio
    Count
    Probability
    SoundLevel
}
```

The actual enum syntax should follow Fusion's supported enum declaration
and extension grammar. The list above is a category inventory, not a
claim that all categories need to be implemented in the first release.

## 17. External standards and references

Use these references as the authoritative starting points when
implementing the registry. Verify the current edition and the licensing
terms before copying any data into a distributable package.

1.  **BIPM --- The International System of Units (SI Brochure), 9th
    edition, updated 2026**\
    https://www.bipm.org/en/publications/si-brochure/\
    Primary reference for SI definitions, symbols, prefixes, derived
    units and conventions.

2.  **BIPM --- SI base units**\
    https://www.bipm.org/en/measurement-units/si-base-units\
    Reference for the seven SI base quantities and units.

3.  **BIPM --- The SI**\
    https://www.bipm.org/en/measurement-units/\
    Overview of the modern SI and its defining constants.

4.  **NIST --- Guide for the Use of the International System of Units
    (SI), SP 811 / SP 330 resources**\
    https://www.nist.gov/pml/special-publication-811\
    Practical guidance on SI usage, unit symbols and conversions.

5.  **NIST --- SP 330, Section 4: Non-SI units accepted for use with
    SI**\
    https://www.nist.gov/pml/special-publication-330/sp-330-section-4\
    Useful reference for accepted non-SI units and exact relationships
    to SI.

6.  **UCUM --- Unified Code for Units of Measure**\
    https://ucum.org/ucum\
    Useful model for machine-readable unit codes, compositional
    expressions and unambiguous electronic communication. UCUM is a code
    system, not a replacement for Fusion's type system.

7.  **IEC --- Binary prefixes**\
    https://www.iec.ch/\
    Use IEC terminology for `Ki`, `Mi`, `Gi` and related binary
    prefixes. Cross-check the current IEC standard and BIPM SI Brochure.

## 18. Final recommendations

1.  Keep the unit library outside Fusion's compiler core.
2.  Keep dimensional semantics stable; make implementation and registry
    data extensible.
3.  Make each category independently extendable, such as
    `Extend Units.Distance`.
4.  Use SI dimensions as the mathematical foundation.
5.  Store unit metadata separately from enum names and symbols.
6.  Generate prefixed variants only where allowed.
7.  Support compound units through dimensional algebra rather than an
    endless enum list.
8.  Distinguish semantic quantity kinds even when their dimensions
    match.
9.  Treat affine, logarithmic, empirical and reference-based conversions
    as special cases.
10. Make symbols case-sensitive and preserve their canonical spelling.
11. Keep domain-specific and historical units in optional packages.
12. Add tests for conversion correctness, dimensional validity and
    extension conflicts.

**Core design principle:** The enum identifies the quantity category and
provides an extensible vocabulary. The unit registry defines the
scientific meaning. The compiler enforces dimensional and semantic
rules. The runtime performs conversions and formatting.

This separation should let Fusion support everyday application
development, scientific computing, engineering simulation, embedded
systems and game development without making the compiler itself
responsible for maintaining an ever-growing list of units.
