# Units - ChatGPT's first list (the user, 2026-12-16)

Input for 72.11 (Rule 3c - input, not decisions). Pasted by the user as an example of the structure they want:
`Units` holding its kinds (`Units.Distance`, `Units.Time` ...), each a list of units (Q.200 B, D.348). ChatGPT's full
brief comes next and goes beside this file.

Notes (Claude, 2026-12-16) - what the list needs before it becomes Fusion:
- Names past ASCII (`µm`, `°C`, `m²`, `Ω`, `N·m`) - Fusion source is ASCII (Rule 2) - Q.204
- One name in several kinds: `g` (gram, g-force), `Hz` (Frequency, ClockSpeed, FrameRate), `rad` (angle, absorbed
  dose), `B` (byte, bel), `dB`, `mW`, `J/K`, `mΩ` - Q.205
- Not a plain factor: temperatures (an offset - absolute against difference), `mo` / `yr` (not a fixed length), the
  logarithmic units (dB, Np, pH) - asked after the brief
- Names with `/` and `·` (`km/h`, `N·m`) - a unit's name, not combined units (combining comes later, D.347)

```text
Enum Units {

    // ==========================================
    // SI BASE UNITS
    // ==========================================

    Distance ("qm", "rm", "ym", "zm", "am", "fm", "pm", "nm", "µm", "mm", "cm", "dm", "m", "dam", "hm", "km", "Mm", "Gm", "Tm", "Pm", "Em", "Zm", "Ym")

    Time ("as", "fs", "ps", "ns", "µs", "ms", "s", "min", "h", "d", "wk", "mo", "yr")

    Mass ("ng", "µg", "mg", "g", "kg", "t", "kt", "Mt", "Da")

    Temperature ("K", "°C", "°F", "mK", "µK")

    ElectricCurrent ("nA", "µA", "mA", "A", "kA", "MA")

    AmountOfSubstance ("nmol", "µmol", "mmol", "mol", "kmol")

    LuminousIntensity ("cd", "mcd", "kcd")


    // ==========================================
    // GEOMETRY
    // ==========================================

    Area ("nm²", "µm²", "mm²", "cm²", "m²", "km²", "ha", "ac")

    Volume ("mm³", "cm³", "m³", "km³", "mL", "L", "kL", "ML", "gal", "qt", "pt", "cup", "floz")

    Angle ("nrad", "µrad", "mrad", "rad", "°", "arcmin", "arcsec", "rev")

    SolidAngle ("sr")


    // ==========================================
    // MECHANICS
    // ==========================================

    Speed ("mm/s", "cm/s", "m/s", "km/h", "km/s", "mph", "ft/s", "kn")

    Acceleration ("m/s²", "cm/s²", "km/s²", "g", "Gal")

    Force ("µN", "mN", "N", "kN", "MN", "GN", "lbf", "kgf")

    Pressure ("Pa", "kPa", "MPa", "GPa", "bar", "mbar", "atm", "psi", "torr", "mmHg")

    Torque ("N·m", "kN·m", "lbf·ft", "lbf·in")

    Momentum ("kg·m/s", "g·m/s")

    Density ("kg/m³", "g/cm³", "g/L", "lb/ft³")

    Viscosity ("Pa·s", "mPa·s", "cP", "P")

    SurfaceTension ("N/m", "mN/m", "dyn/cm")


    // ==========================================
    // ENERGY AND THERMODYNAMICS
    // ==========================================

    Energy ("J", "kJ", "MJ", "GJ", "TJ", "Wh", "kWh", "MWh", "GWh", "cal", "kcal", "eV", "keV", "MeV", "GeV", "BTU")

    Power ("mW", "W", "kW", "MW", "GW", "TW", "hp")

    HeatCapacity ("J/K", "kJ/K")

    SpecificHeatCapacity ("J/(kg·K)", "kJ/(kg·K)")

    ThermalConductivity ("W/(m·K)")

    HeatFlux ("W/m²", "kW/m²")

    Entropy ("J/K", "kJ/K")


    // ==========================================
    // ELECTRICAL AND ELECTRONICS
    // ==========================================

    ElectricCharge ("pC", "nC", "µC", "mC", "C", "Ah", "mAh")

    Voltage ("µV", "mV", "V", "kV", "MV")

    Resistance ("mΩ", "Ω", "kΩ", "MΩ", "GΩ")

    Conductance ("µS", "mS", "S", "kS")

    Capacitance ("pF", "nF", "µF", "mF", "F")

    Inductance ("nH", "µH", "mH", "H")

    MagneticFlux ("nWb", "µWb", "mWb", "Wb")

    MagneticFluxDensity ("µT", "mT", "T", "kT")

    Frequency ("mHz", "Hz", "kHz", "MHz", "GHz", "THz")

    ElectricalPower ("mW", "W", "kW", "MW", "VA", "kVA", "MVA")

    Impedance ("mΩ", "Ω", "kΩ", "MΩ")


    // ==========================================
    // COMPUTING AND DATA
    // ==========================================

    Memory ("B", "kB", "MB", "GB", "TB", "PB", "EB", "KiB", "MiB", "GiB", "TiB", "PiB", "EiB")

    DataTransfer ("bit", "kbit", "Mbit", "Gbit", "Tbit", "B/s", "kB/s", "MB/s", "GB/s", "KiB/s", "MiB/s", "GiB/s")

    ClockSpeed ("Hz", "kHz", "MHz", "GHz", "THz")

    Pixel ("px", "kpx", "Mpx")

    Resolution ("dpi", "ppi", "px/m", "px/in")

    FrameRate ("fps", "Hz")


    // ==========================================
    // CHEMISTRY
    // ==========================================

    Concentration ("mol/m³", "mol/L", "mmol/L", "µmol/L", "mg/L", "g/L", "ppm", "ppb")

    MolarMass ("g/mol", "kg/mol")

    CatalyticActivity ("kat", "mkat", "µkat", "U")

    PH ("pH")


    // ==========================================
    // LIGHT AND RADIATION
    // ==========================================

    LuminousFlux ("lm", "klm")

    Illuminance ("lx", "klx")

    Luminance ("cd/m²", "nit")

    RadioactiveActivity ("Bq", "kBq", "MBq", "GBq", "Ci")

    AbsorbedDose ("Gy", "mGy", "µGy", "kGy", "rad")

    DoseEquivalent ("Sv", "mSv", "µSv", "nSv", "rem")


    // ==========================================
    // LOGARITHMIC UNITS
    // ==========================================

    SoundLevel ("dB", "dBA", "dBC", "phon", "sone")

    LogarithmicRatio ("dB", "Np", "B")
}
```
