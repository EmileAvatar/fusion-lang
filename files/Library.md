# Fusion library - modules and classes

**Generated from src/stdlib/** by `python check.py --builtins` (Task 71.7c, tools/library_doc.py) - do not edit by hand.

Fusion's own library modules, each written in Fusion, and their classes. The core - every built-in function, the type classes and how each core type is built - is in [Builtins.md](Builtins.md).

Modules: `Fusion.Currency`

## Module Fusion.Currency

`src/stdlib/Fusion/Currency/Currency.fusion`

The Currency module (Task 47.2b, D.186) - written in Fusion; the compiler adds it to a program that uses money. money is only a container of its four values (D.186): what a currency means - its places, its symbol - and every rule that rounds, divides or converts is here. m / n, m.convert(...), m.split(3) ... are calls of these statics. No rate is ever fetched (the hard rule): a conversion takes the rate the developer passes in. Every active ISO 4217 currency: its code, its places (minor units) and its symbol - at most 4 bytes (D.184): a longer symbol is kept as the code (AED, OMR). Not money: XAU, XAG, XPD, XPT, XDR and the other units without places.

### class Currency

#### constructor()

#### static bool function known(string code)

Parameters:
- `code` (string)

Returns: bool

#### static int function places(string code)

Its places (minor units): ZAR 2, JPY 0, KWD 3 - an unknown code is a CurrencyError

Parameters:
- `code` (string)

Returns: int

#### static string function symbol(string code)

Parameters:
- `code` (string)

Returns: string

#### static money function of(decimal amount, string code)

An amount in a currency: its places and symbol from the table, rounded once by [numbers] rounding

Parameters:
- `amount` (decimal)
- `code` (string)

Returns: money

#### static money function round(money m, int digits)

Parameters:
- `m` (money)
- `digits` (int)

Returns: money

#### static money function roundWith(money m, int digits, Rounding mode)

Parameters:
- `m` (money)
- `digits` (int)
- `mode` (Rounding)

Returns: money

#### static money function settle(money m)

To its currency's places - an amount that can be paid: R12.345 -> R12.34 (Rounding.halfEven)

Parameters:
- `m` (money)

Returns: money

#### static money function divide(money m, int n)

m / n keeps the money's own places, rounded once by [numbers] rounding; split(m, n) when the parts must add up

Parameters:
- `m` (money)
- `n` (int)

Returns: money

#### static money function percent(money m, decimal rate)

A percentage, rounded to the money's own places: percent(R200.00, 15.5) is R31.00

Parameters:
- `m` (money)
- `rate` (decimal)

Returns: money

#### static List<money> function split(money m, int n)

n parts that add up exactly (Fowler): R100.00 / 3 is R33.34 + R33.33 + R33.33 - the left-over smallest steps go to the first parts, one each

Parameters:
- `m` (money)
- `n` (int)

Returns: List<money>

#### static List<money> function splitBy(money m, List<int> ratios)

Parts by ratios - splitBy(R100.00, [70, 30]) is R70.00 + R30.00; they add up exactly

Parameters:
- `m` (money)
- `ratios` (List<int>)

Returns: List<money>

#### static money function convert(money m, string from, string to, decimal rate)

From one currency to another with the developer's rate - never fetched (the hard rule); rounded once to the new currency's places

Parameters:
- `m` (money)
- `from` (string)
- `to` (string)
- `rate` (decimal)

Returns: money

#### static string function format(money m)

The symbol and the amount with its thousands grouped: R1,234,567.89, -$5.00

Parameters:
- `m` (money)

Returns: string
