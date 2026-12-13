# Template files - document first, code inside (an invoice sample)

An idea for FEATURES 72.14 (the user, 2026-12-13) - nothing here is built. The document (XML, HTML) is the host; the
Fusion code sits inside `{{ }}` - inverted embedding, as PHP, Razor and Jinja do
([Sugar_in_other_languages.md](../Sugar_in_other_languages.md), kind 10).

| File | What it is |
|---|---|
| [invoice.template.xml](invoice.template.xml) | the XML template - an invoice with its lines, subtotal, VAT and total |
| [invoice.template.html](invoice.template.html) | the same invoice as a web page |
| [invoice.output.xml](invoice.output.xml) | what the XML template makes from the data below |
| [invoice.output.html](invoice.output.html) | what the HTML template makes - open it in a browser |

#### The template's parts
| Written | Means |
|---|---|
| `{{ invoice.number }}` | a value, escaped for the document's format (`&` -> `&amp;`, `<` -> `&lt;`) |
| `{{ line.quantity * line.price }}` | any Fusion expression - worked out while the program runs |
| `{{ for line in invoice.lines }}` ... `{{ end }}` | the lines between repeated for each item |
| `{{ if invoice.discount > 0m }}` ... `{{ end }}` | the lines between only when the condition holds |
| `{{-- ... --}}` | a comment - never in the output |

#### The Fusion side
```fusion
class Line
    public string item
    public int quantity
    public money price

class Company
    public string name
    public string vatNumber = ""
    public string address = ""

class Invoice
    public string number
    public string date
    public string currency = "ZAR"
    public List<Line> lines = []
    public int vatRate = 15
    public money discount = 0m
    public money function subtotal()
        money sum = 0m
        for line in lines
            sum = sum + line.price * line.quantity
        return sum
    public money function vat()
        return subtotal() * vatRate / 100          // rounded as money rounds (halfEven - D.176)
    public money function total()
        return subtotal() + vat() - discount

void function main()
    Invoice invoice = Invoice() {                  // a builder block (72.2)
        number = "INV-2026-0042"
        date = "2026-12-13"
        lines.add(Line("Keyboard", 2, 450.00m))
        lines.add(Line("Monitor", 1, 3200.00m))
        lines.add(Line("USB cable <1m>", 3, 85.50m))
    }
    Company seller = Company() { name = "Fusion Tools (Pty) Ltd"; vatNumber = "4123456789" }
    Company buyer = Company() { name = "Acme & Sons"; address = "12 Main Road, Cape Town" }

    Template xml = Template.load("invoice.template.xml")     // checked while compiling (below)
    Template html = Template.load("invoice.template.html")
    writeText("invoice.xml", xml.render(invoice, seller, buyer))
    writeText("invoice.html", html.render(invoice, seller, buyer))
```

#### What the compiler would check
- Every name in the template exists and has the right type - `{{ invoice.totl() }}` is a compile error with the
  template's file and line, not a blank in the output
- The template's own shape - an XML template must still be well-formed XML once its `{{ }}` parts are filled
- Values escaped for the format by default - `Acme & Sons` becomes `Acme &amp; Sons`, `USB cable <1m>` becomes
  `USB cable &lt;1m&gt;`; a value placed raw on purpose is written so (a form to decide when 72.14 is built)
- No code runs while compiling - the template is read and checked, then turned into ordinary Fusion that writes the
  document (D.331: a front end, not code that writes code)

#### The numbers in the sample
| Item | Quantity | Price | Total |
|---|---|---|---|
| Keyboard | 2 | 450.00 | 900.00 |
| Monitor | 1 | 3200.00 | 3200.00 |
| USB cable <1m> | 3 | 85.50 | 256.50 |
| Subtotal | | | 4356.50 |
| VAT 15% | | | 653.48 (653.475, half-even) |
| Total | | | 5009.98 |
