"""Concept-specific inline SVG diagram generator for all 43 Java OOP syllabus topics."""
from html import escape


def _svg_wrap(title: str, inner: str, height: int = 270) -> str:
    return (
        f'<svg viewBox="0 0 760 {height}" class="oops-diagram-svg" role="img" '
        f'aria-label="{escape(title)}" xmlns="http://www.w3.org/2000/svg">'
        '<defs>'
        '<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        '<path d="M 0 1 L 10 5 L 0 9 z" fill="#2563eb"/>'
        '</marker>'
        '<marker id="inheritArrow" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="10" markerHeight="10" orient="auto">'
        '<path d="M 1 1 L 11 6 L 1 11 z" fill="#ffffff" stroke="#0f172a" stroke-width="1.5"/>'
        '</marker>'
        '</defs>'
        f'<rect x="2" y="2" width="756" height="{height - 4}" rx="12" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>'
        f'<text x="20" y="28" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#0f172a">{escape(title)}</text>'
        f'{inner}'
        '</svg>'
    )


def _box(x: int, y: int, w: int, h: int, title: str, lines: list[str], fill: str = "#eff6ff", stroke: str = "#2563eb", header_fill: str = "#1d4ed8") -> str:
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="28" rx="8" fill="{header_fill}"/>',
        f'<rect x="{x}" y="{y+20}" width="{w}" height="8" fill="{header_fill}"/>',
        f'<text x="{x + w // 2}" y="{y + 19}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="700" fill="#ffffff">{escape(title)}</text>',
    ]
    for idx, line in enumerate(lines):
        parts.append(
            f'<text x="{x + 12}" y="{y + 47 + idx * 18}" font-family="Consolas, monospace" font-size="11.5" fill="#1e293b">{escape(line)}</text>'
        )
    return "".join(parts)


def _flow(steps: list[tuple[str, str]], title: str) -> str:
    inner = []
    n = len(steps)
    box_w = min(155, (700 - (n - 1) * 24) // n)
    start_x = (760 - (n * box_w + (n - 1) * 24)) // 2
    for i, (head, sub) in enumerate(steps):
        x = start_x + i * (box_w + 24)
        inner.append(_box(x, 68, box_w, 130, head, sub.split("|"), fill="#ffffff", stroke="#3b82f6", header_fill="#1e40af"))
        if i < n - 1:
            x1 = x + box_w
            x2 = x1 + 22
            inner.append(f'<line x1="{x1}" y1="133" x2="{x2}" y2="133" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>')
    return _svg_wrap(title, "".join(inner), height=235)


def _compare(left_title: str, left_items: list[str], right_title: str, right_items: list[str], title: str) -> str:
    inner = [
        _box(36, 54, 315, 185, left_title, left_items, fill="#fefce8", stroke="#ca8a04", header_fill="#a16207"),
        _box(409, 54, 315, 185, right_title, right_items, fill="#ecfeff", stroke="#0891b2", header_fill="#0e7490"),
        '<text x="380" y="150" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="800" fill="#475569">VS</text>',
    ]
    return _svg_wrap(title, "".join(inner), height=265)


def _uml_pair(parent_title: str, parent_lines: list[str], child_title: str, child_lines: list[str], rel_label: str, title: str, is_interface: bool = False) -> str:
    dash = ' stroke-dasharray="6,4"' if is_interface else ""
    inner = [
        _box(240, 44, 280, 86, parent_title, parent_lines, fill="#f0fdf4", stroke="#16a34a", header_fill="#15803d"),
        f'<line x1="380" y1="176" x2="380" y2="133" stroke="#0f172a" stroke-width="1.8"{dash} marker-end="url(#inheritArrow)"/>',
        f'<text x="392" y="160" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" font-weight="600" fill="#334155">{escape(rel_label)}</text>',
        _box(240, 178, 280, 92, child_title, child_lines, fill="#eff6ff", stroke="#2563eb", header_fill="#1d4ed8"),
    ]
    return _svg_wrap(title, "".join(inner), height=290)


def _memory_stack_heap(stack_lines: list[str], heap_boxes: list[tuple[str, list[str]]], title: str) -> str:
    inner = [
        _box(34, 52, 240, 195, "JVM Stack (Frames)", stack_lines, fill="#fff7ed", stroke="#ea580c", header_fill="#c2410c"),
    ]
    y_pos = 52
    for idx, (h_title, h_lines) in enumerate(heap_boxes):
        h = 38 + len(h_lines) * 18
        inner.append(_box(380, y_pos, 340, h, h_title, h_lines, fill="#f0fdf4", stroke="#16a34a", header_fill="#15803d"))
        inner.append(f'<line x1="274" y1="{98 + idx * 54}" x2="377" y2="{y_pos + 30}" stroke="#2563eb" stroke-width="2" marker-end="url(#arrow)"/>')
        y_pos += h + 16
    return _svg_wrap(title, "".join(inner), height=max(265, y_pos + 16))


def _hierarchy_tree(root_title: str, root_lines: list[str], children: list[tuple[str, list[str]]], title: str, dashed: bool = False) -> str:
    inner = [
        _box(245, 44, 270, 76, root_title, root_lines, fill="#faf5ff", stroke="#7e22ce", header_fill="#6b21a8"),
    ]
    n = len(children)
    w = min(215, (700 - (n - 1) * 20) // n)
    start_x = (760 - (n * w + (n - 1) * 20)) // 2
    dash = ' stroke-dasharray="6,4"' if dashed else ""
    for i, (c_title, c_lines) in enumerate(children):
        cx = start_x + i * (w + 20)
        mid_x = cx + w // 2
        inner.append(f'<line x1="{mid_x}" y1="168" x2="380" y2="122" stroke="#0f172a" stroke-width="1.6"{dash} marker-end="url(#inheritArrow)"/>')
        inner.append(_box(cx, 170, w, 92, c_title, c_lines, fill="#eff6ff", stroke="#2563eb", header_fill="#1d4ed8"))
    return _svg_wrap(title, "".join(inner), height=282)


DIAGRAMS: dict[int, callable] = {
    1: lambda: _compare("Procedural Programming", ["Global/Shared Data", "Top-down Functions", "calcArea(w, h)", "calcTax(income)", "Harder to scale safely"], "Object-Oriented (OOP)", ["Data + Behavior Bundled", "BankAccount Object", "- balance (private)", "+ deposit(amt)", "+ withdraw(amt)"], "Topic 1: Procedural vs Object-Oriented Architecture"),
    2: lambda: _flow([("Encapsulation", "Hide state|Expose safe methods"), ("Inheritance", "Reuse parent|IS-A hierarchy"), ("Polymorphism", "One interface|Many forms"), ("Abstraction", "Show what|Hide how")], "Topic 2: The Four Pillars of Object-Oriented Programming"),
    3: lambda: _flow([("JDK", "javac Compiler|Dev Tools + JRE"), ("JRE", "Class Libraries|Runtime + JVM"), ("JVM", "Bytecode Engine|Windows / Linux / Mac")], "Topic 3: JDK, JRE, and JVM Platform Independence"),
    4: lambda: _flow([("Hello.java", "Human-readable|Java Source Code"), ("javac", "Syntax Check|Generates .class"), ("Bytecode", "Platform-neutral|JVM Instructions"), ("JVM Exec", "Verify & JIT|Native CPU Run")], "Topic 4: Java Compilation & Bytecode Execution Pipeline"),
    5: lambda: _compare("8 Primitive Types", ["byte (8-bit)", "short (16-bit)", "int (32-bit)", "long (64-bit)", "float / double", "char / boolean"], "Type Casting Flow", ["Widening (Auto):", "int -> long -> double", "", "Narrowing (Explicit):", "(int) 9.87  -> 9"], "Topic 5: Java Primitives & Widening vs Narrowing Casting"),
    6: lambda: _memory_stack_heap(["String s = \"Java\"", "int[] nums -> 0x20B"], [("Heap: String Pool", ["\"Java\" (immutable)"]), ("Heap: Array Object", ["length: 3", "[0]=10, [1]=20, [2]=30"])], "Topic 6: Reference Types, Immutable Strings & Arrays in Heap"),
    7: lambda: _flow([("Condition", "if / switch|Branch Decision"), ("Iteration", "for / while|Repeat Block"), ("Method Call", "Stack Frame|Pass Arguments"), ("Return", "Typed Result|Pop Frame")], "Topic 7: Control Flow & Method Call Stack"),
    8: lambda: _uml_pair("Real-World Entity: Car", ["Attributes: brand, speed", "State: engineOn = true"], "Software Class: Car", ["- String brand", "- int speed", "+ accelerate(int delta)"], "models into", "Topic 8: Modeling Real-World Entities as Java Objects"),
    9: lambda: _flow([("Class Blueprint", "class Student {|  String name;|}"), ("new Operator", "Allocates Heap|Memory for Object"), ("Constructor", "Initializes Fields|Returns Ref"), ("Object Ref", "Student s1 = ...|Calls s1.study()")], "Topic 9: From Class Blueprint to Live Object via 'new'"),
    10: lambda: _compare("Instance Variables", ["Declared inside class", "Live in Heap object", "Defaults: 0, false, null", "Persist per object"], "Local Variables", ["Declared inside method", "Live in Stack frame", "NO default value", "Must initialize before use"], "Topic 10: Instance Variables vs Local Variables"),
    11: lambda: _memory_stack_heap(["main() frame:", "  int x = 42", "  Book b1 -> 0x1A4", "  Book b2 -> 0x1A4"], [("Heap @ 0x1A4 (Book)", ["title = \"Clean Java\"", "pages = 320", "(shared by b1 & b2)"])], "Topic 11: Stack Frames vs Heap Object References"),
    12: lambda: _hierarchy_tree("Constructor Forms", ["Same name as Class, no return type"], [("Default", ["Car() {", "  speed = 0;", "}"]), ("Parameterized", ["Car(String m) {", "  model = m;", "}"]), ("Copy Pattern", ["Car(Car other) {", "  model = other.model;", "}"])], "Topic 12: Default, Parameterized, and Copy Constructors"),
    13: lambda: _flow([("Box()", "Calls this(1,1,1)|Delegation"), ("Box(int side)", "Calls this(s,s,s)|Uniform Setup"), ("Box(w, h, d)", "Assigns Fields|Single Source")], "Topic 13: Constructor Overloading & this() Chaining"),
    14: lambda: _memory_stack_heap(["setAge(int age):", "  age = 21 (param)", "  this -> 0x3F0"], [("Heap @ 0x3F0 (Student)", ["this.age = 21", "this.name = \"Riya\""])], "Topic 14: How 'this' Disambiguates Instance Fields on the Heap"),
    15: lambda: _compare("static (Class-Level)", ["One shared copy", "Loaded with Class", "Call: Counter.total", "No 'this' reference"], "Instance (Object-Level)", ["Separate per object", "Created on 'new'", "Call: obj.count", "Has 'this' reference"], "Topic 15: static Members vs Instance Members"),
    16: lambda: _flow([("1. static Vars", "Class Load Time|Once per JVM"), ("2. static Block", "static { ... }|Before main()"), ("3. Instance Block", "{ ... }|Every 'new' Call"), ("4. Constructor", "ClassName()|After Init Block")], "Topic 16: Java Initialization Order"),
    17: lambda: _svg_wrap("Topic 17: Access Modifiers Visibility Matrix", _box(36, 52, 688, 195, "Modifier Scope Comparison (Accessible From)", [
        "Modifier         | Same Class | Same Package | Subclass (Other Pkg) | World",
        "-----------------+------------+--------------+----------------------+-------",
        "public           |    YES     |     YES      |         YES          |  YES  ",
        "protected        |    YES     |     YES      |         YES          |  NO   ",
        "default (pkg)    |    YES     |     YES      |         NO           |  NO   ",
        "private          |    YES     |     NO       |         NO           |  NO   ",
    ], fill="#ffffff", stroke="#2563eb", header_fill="#1e3a8a"), height=265),
    18: lambda: _flow([("Created (new)", "Reachable via|Stack Ref"), ("In Use", "Active calls|final fields locked"), ("Unreachable", "Ref = null or|Out of scope"), ("GC Swept", "Garbage Collector|Reclaims Heap")], "Topic 18: Object Lifecycle, Garbage Collection & final Fields"),
    19: lambda: _uml_pair("Vehicle (Superclass)", ["# String brand", "+ startEngine()"], "ElectricCar (Subclass extends Vehicle)", ["- int batteryKwh", "+ chargeBattery()"], "IS-A (extends)", "Topic 19: Single Inheritance & IS-A Relationship"),
    20: lambda: _hierarchy_tree("Animal (Base)", ["+ eat()"], [("Dog extends Animal", ["Single Inheritance", "+ bark()"]), ("Puppy extends Dog", ["Multilevel Chain", "+ weep()"]), ("Cat extends Animal", ["Hierarchical Branch", "+ meow()"])], "Topic 20: Single, Multilevel, and Hierarchical Inheritance"),
    21: lambda: _svg_wrap("Topic 21: The Diamond Problem (Why Java Disallows Multiple Class Inheritance)",
        _box(260, 42, 240, 62, "Device", ["+ powerOn()"], fill="#fefce8", stroke="#ca8a04", header_fill="#a16207")
        + _box(90, 128, 220, 62, "Printer extends Device", ["+ powerOn() { ... }"], fill="#eff6ff", stroke="#2563eb", header_fill="#1d4ed8")
        + _box(450, 128, 220, 62, "Scanner extends Device", ["+ powerOn() { ... }"], fill="#eff6ff", stroke="#2563eb", header_fill="#1d4ed8")
        + _box(210, 212, 340, 62, "AllInOne ??? (Disallowed)", ["Ambiguous: Printer or Scanner powerOn()?"], fill="#fef2f2", stroke="#dc2626", header_fill="#b91c1c")
        + '<line x1="200" y1="128" x2="320" y2="104" stroke="#0f172a" stroke-width="1.5" marker-end="url(#inheritArrow)"/>'
        + '<line x1="560" y1="128" x2="440" y2="104" stroke="#0f172a" stroke-width="1.5" marker-end="url(#inheritArrow)"/>'
        + '<line x1="300" y1="212" x2="220" y2="190" stroke="#dc2626" stroke-width="1.6" stroke-dasharray="5,4"/>'
        + '<line x1="460" y1="212" x2="540" y2="190" stroke="#dc2626" stroke-width="1.6" stroke-dasharray="5,4"/>',
        height=290),
    22: lambda: _uml_pair("Employee (Parent)", ["# String name", "# double salary", "+ describe()"], "Manager (Child using super)", ["super(name, salary);", "super.describe();", "+ double bonus;"], "super accesses parent", "Topic 22: The 'super' Keyword for Members and Constructors"),
    23: lambda: _flow([("1. GrandParent()", "Object() -> Base|Constructor First"), ("2. Parent()", "Initializes Parent|Fields Next"), ("3. Child()", "Initializes Child|Fields Last")], "Topic 23: Top-Down Constructor Chaining in Inheritance"),
    24: lambda: _hierarchy_tree("java.lang.Object (Root)", ["+ toString()  + equals(Object)  + hashCode()"], [("User Class", ["Inherits Object", "even without extends"]), ("Custom Override", ["Overrides toString()", "for readable logs"]), ("Value Equality", ["Overrides equals()", "and hashCode() together"])], "Topic 24: java.lang.Object Root Class Methods"),
    25: lambda: _compare("final Class", ["public final class MathUtil", "Cannot be subclassed", "Protects invariants", "e.g. java.lang.String"], "final Method", ["public final void verify()", "Class CAN be extended", "Method CANNOT be overridden", "Locks critical behavior"], "Topic 25: Preventing Extension & Overriding with 'final'"),
    26: lambda: _compare("Inheritance (IS-A)", ["class Car extends Engine", "Tight coupling", "Exposes parent API", "Rigid hierarchy"], "Composition (HAS-A)", ["class Car {", "  private Engine engine;", "}", "Swap parts at runtime!"], "Topic 26: Composition (HAS-A) vs Inheritance (IS-A)"),
    27: lambda: _hierarchy_tree("sealed class Shape permits Circle, Rect", ["Restricted Subtype Set"], [("final class Circle", ["Leaf: cannot extend"]), ("sealed class Rect", ["Permits Square only"]), ("non-sealed Triangle", ["Open for extension"])], "Topic 27: Sealed Classes & Explicit 'permits' Control"),
    28: lambda: _hierarchy_tree("Polymorphism: One Message, Many Behaviors", ["shape.draw()"], [("Compile-Time", ["Method Overloading", "Resolved by javac"]), ("Runtime", ["Method Overriding", "Resolved by JVM"])], "Topic 28: Compile-Time vs Runtime Polymorphism"),
    29: lambda: _svg_wrap("Topic 29: Method Overloading (Same Name, Different Parameter Lists)", _box(60, 54, 640, 185, "class Calculator (Static Binding at Compile Time)", [
        "int    add(int a, int b)          ->  calc.add(2, 3)         => 5",
        "double add(double a, double b)    ->  calc.add(2.5, 3.5)     => 6.0",
        "int    add(int a, int b, int c)   ->  calc.add(1, 2, 3)      => 6",
        "",
        "Note: Return type ALONE does not overload a method!",
    ], fill="#eff6ff", stroke="#2563eb", header_fill="#1d4ed8"), height=260),
    30: lambda: _flow([("1. Exact Match", "int -> int|Highest Priority"), ("2. Widening", "int -> long|or double"), ("3. Autoboxing", "int -> Integer|Wrapper Type"), ("4. Varargs", "int... nums|Lowest Priority")], "Topic 30: Java Overload Resolution Precedence"),
    31: lambda: _uml_pair("Payment (Parent)", ["+ process(double amt)", "returns Receipt"], "UpiPayment (Child @Override)", ["@Override", "+ public void process(double amt)", "Same signature, >= visibility"], "@Override contract", "Topic 31: Method Overriding Contract & Annotations"),
    32: lambda: _memory_stack_heap(["Notification n =", "  new EmailAlert();", "n.send()  -->  JVM checks", "actual Heap type!"], [("Heap: EmailAlert Object", ["Class ptr -> EmailAlert vtable", "Executes EmailAlert.send()"])], "Topic 32: Dynamic Method Dispatch via Runtime Object Type"),
    33: lambda: _flow([("Upcasting (Safe)", "Animal a = new Dog();|Implicit"), ("Type Guard", "if (a instanceof Dog d)|Java 16+ Pattern"), ("Downcasting", "d.fetchBall();|Safe Child Access")], "Topic 33: Upcasting, Downcasting & Pattern Matching instanceof"),
    34: lambda: _compare("Covariant Return (Override)", ["Parent: Shape create()", "Child: Circle create()", "Circle IS-A Shape", "Runtime polymorphism OK"], "Static Method Hiding", ["Parent: static void log()", "Child: static void log()", "Resolved by Reference", "NOT overridden at runtime"], "Topic 34: Covariant Returns vs Static Method Hiding"),
    35: lambda: _flow([("List<Shape>", "Holds Circle,|Rect, Triangle"), ("Uniform Loop", "for (Shape s : list)|s.area()"), ("Zero if/else", "Open/Closed|Principle")], "Topic 35: Polymorphic Collections & Clean Extensible Design"),
    36: lambda: _uml_pair("Encapsulated BankAccount", ["- double balance (hidden)", "- String owner (hidden)"], "Public Controlled API", ["+ getBalance()", "+ deposit(double amt)  // validates > 0", "+ withdraw(double amt) // checks funds"], "Controlled Access Gate", "Topic 36: Encapsulation via Private State & Validated Methods"),
    37: lambda: _flow([("final class", "Prevents subclass|mutation"), ("private final fields", "Set once in|constructor"), ("Defensive Copy", "new Date(d.getTime())|Protects internals"), ("No Setters", "Thread-safe|Immutable Value")], "Topic 37: Immutability & Defensive Copying Pipeline"),
    38: lambda: _compare("Traditional POJO (30+ lines)", ["private final int id;", "private final String name;", "Constructor + getters", "equals, hashCode, toString"], "Java Record (1 line)", ["public record User(", "  int id, String name", ") {}", "Auto-generates all!"], "Topic 38: Java Records for Concise Immutable Data Carriers"),
    39: lambda: _compare("What (Abstract Contract)", ["brake.apply()", "payment.pay(500)", "Caller depends only", "on clean contract"], "How (Hidden Implementation)", ["Hydraulic pressure logic", "Card tokenization & gateway", "Can change freely", "without breaking callers"], "Topic 39: Abstraction — Separating What from How"),
    40: lambda: _uml_pair("abstract class ReportExporter", ["- String title", "+ printHeader() { ... }  // concrete", "+ abstract void export(); // no body"], "class PdfExporter extends ReportExporter", ["@Override", "+ void export() { /* PDF bytes */ }"], "extends & implements abstract", "Topic 40: Abstract Classes Combining Shared State & Abstract Methods"),
    41: lambda: _hierarchy_tree("Multiple Capabilities via Interfaces", ["class SmartPhone implements Camera, Gps, MediaPlayer"], [("interface Camera", ["+ takePhoto()"]), ("interface Gps", ["+ getLocation()"]), ("interface MediaPlayer", ["+ playAudio()"])], "Topic 41: Multiple Interface Implementation in Java", dashed=True),
    42: lambda: _svg_wrap("Topic 42: Modern Interface Method Types (Java 8+ / Java 9+)", _box(36, 50, 688, 198, "interface AuditLogger", [
        "void log(String msg);                    // abstract: class MUST implement",
        "default void warn(String msg) { ... }    // default: reusable fallback behavior",
        "static boolean isValid(String m) {...}   // static: helper on AuditLogger.isValid()",
        "private String format(String m) {...}    // private: shared internal helper (Java 9+)",
    ], fill="#f0fdf4", stroke="#16a34a", header_fill="#15803d"), height=265),
    43: lambda: _compare("Use Abstract Class When...", ["Classes share IS-A identity", "Need non-final mutable fields", "Need constructors / protected", "Template method pattern"], "Use Interface When...", ["Define capability (CAN-DO)", "Unrelated classes implement it", "Need multiple inheritance", "API contract / lambda SAM"], "Topic 43: Choosing Abstract Class vs Interface"),
}


def get_diagram_svg(topic_number: int) -> str:
    """Return the dedicated inline SVG diagram for the given topic number (1..43)."""
    builder = DIAGRAMS.get(topic_number)
    if builder:
        return builder()
    return _svg_wrap(f"Topic {topic_number}", _box(180, 70, 400, 120, f"Topic {topic_number}", ["Java OOP Concept"]))
