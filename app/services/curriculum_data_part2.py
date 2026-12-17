"""Java OOP Curriculum Data - Part 2 (Topics 22 to 43: Modules 3 cont., 4, and 5)."""
from app.services.curriculum_data_part1 import _exp

TOPICS_PART_2 = [
    {
        "number": 22,
        "module_number": 3,
        "unit_title": "Unit 3.1: Inheritance Fundamentals",
        "slug": "the-super-keyword",
        "title": "The `super` Keyword: Accessing Parent Members and Constructors",
        "estimated_minutes": 15,
        "story_text": "When a store manager overrides the standard employee greeting to add a VIP welcome, they still want to include the standard greeting first instead of rewriting it. Calling `super.greet()` lets the child class invoke the parent's version cleanly.",
        "intro_text": "The `super` keyword gives a subclass direct access to its immediate parent class's overridden methods, shadowed fields, and constructors.",
        "explanation": _exp(
            "`super` refers to the immediate superclass portion of the current object, enabling `super.field`, `super.method()`, and `super(args...)` constructor invocation.",
            "To reuse parent initialization logic and extend parent methods rather than replacing them blindly.",
            "Without `super`, overriding a method would require copying the parent's logic into the child.",
            "`super(args)` runs the parent constructor first. `super.method()` bypasses dynamic dispatch to call the parent's implementation directly.",
            ["`super(args...)` constructor call", "`super.method()` parent method call", "`super.field` shadowed field access"],
            "class Manager extends Employee {\n    double bonus;\n    Manager(String n, double s, double b) {\n        super(n, s);\n        this.bonus = b;\n    }\n}",
            ["`super(...)` MUST be the first statement in a constructor if written.", "Cannot use both `super(...)` and `this(...)` in the same constructor.", "Cannot chain `super.super.method()` in Java."],
            ["Prevents duplicated initialization code.", "Supports incremental behavioral extension."],
            ["Only reaches the immediate parent, not grandparent."],
            ["Extending framework base classes", "Customizing Swing/Android lifecycle methods (`super.onCreate()`)"],
        ),
        "diagram_caption": "Manager subclass delegating base initialization and behavior to Employee via `super`.",
        "example_code": """public class Main {
    static class Employee {
        protected String name;
        protected double baseSalary;
        Employee(String name, double baseSalary) {
            this.name = name;
            this.baseSalary = baseSalary;
        }
        double totalPay() { return baseSalary; }
    }

    static class Manager extends Employee {
        private double bonus;
        Manager(String name, double baseSalary, double bonus) {
            super(name, baseSalary);
            this.bonus = bonus;
        }
        @Override
        double totalPay() {
            return super.totalPay() + bonus;
        }
    }

    public static void main(String[] args) {
        Manager m = new Manager("Sneha", 80000, 15000);
        System.out.println(m.name + " pay: $" + m.totalPay());
    }
}""",
        "example_explanation": [
            {"line": "super(name, baseSalary);", "explanation": "Delegates initialization of inherited fields to Employee's constructor."},
            {"line": "return super.totalPay() + bonus;", "explanation": "Reuses parent calculation and adds the Manager bonus."},
        ],
        "example_output": "Sneha pay: $95000.0",
        "real_world_app": "Android `Activity.onCreate()` and Spring Security adapters rely on calling `super` to preserve base behavior.",
        "practice": {
            "beginner": "Create `Person(String name)` and `Student(String name, String regNo)` using `super(name)`.",
            "intermediate": "Override `describe()` in `Student` to print `super.describe() + \" - \" + regNo`.",
            "advanced": "Explain why `super.super.method()` is prohibited in Java.",
        },
        "starter_code": """public class Main {
    static class Parent { int x = 10; }
    static class Child extends Parent {
        int x = 20;
        void show() { System.out.println(super.x + " vs " + this.x); }
    }
    public static void main(String[] args) { new Child().show(); }
}""",
        "questions": [
            ("mcq", "beginner", "Where must `super(...)` appear if explicitly written inside a subclass constructor?", None, None, "Like `this(...)`, `super(...)` must be the very first statement.", [("Anywhere", False), ("First statement", True), ("Last statement", False), ("Inside a loop", False)]),
            ("true_false", "beginner", "Java supports `super.super.method()` to skip the immediate parent and call the grandparent directly.", None, None, "Java forbids `super.super` because it breaks encapsulation.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class A { int v = 5; }\n  static class B extends A { int v = 9; void p(){ System.out.println(super.v + v); } }\n  public static void main(String[] a){ new B().p(); }\n}", "14", "super.v is 5 and B's v is 9, so 5 + 9 = 14.", []),
            ("code_correction", "intermediate", "Fix `Child` when `Parent` only has `Parent(String name)`: `class Child extends Parent { Child() {} }`", None, "super(\"default\");||KEYWORDS:super(", "Insert `super(\"...\");` as the first line since Parent has no no-arg constructor.", []),
            ("concept", "advanced", "Why can't `super` be used inside a `static` method?", None, "KEYWORDS:instance||KEYWORDS:object", "Because `super` refers to the parent portion of a live object instance.", []),
        ],
    },
    {
        "number": 23,
        "module_number": 3,
        "unit_title": "Unit 3.1: Inheritance Fundamentals",
        "slug": "constructor-execution-order-inheritance",
        "title": "Constructor Execution Order in Inheritance Hierarchies",
        "estimated_minutes": 14,
        "story_text": "You can never build the second floor of a house before pouring the concrete foundation and framing the first floor. Java constructs objects in the exact same bottom-up structural order—starting at `java.lang.Object`, then the parent class, and finally the child class.",
        "intro_text": "Whenever you instantiate a subclass, every ancestor constructor executes from top to bottom before the child's own constructor body runs. Knowing this prevents subtle null-field bugs when constructors call overridable methods.",
        "explanation": _exp(
            "In an inheritance chain `Object -> A -> B -> C`, instantiating `new C()` executes constructors strictly top-down: `Object()`, `A()`, `B()`, then `C()`.",
            "To ensure inherited parent state is fully valid before subclass code accesses it.",
            "Calling an overridden method inside a parent constructor can execute child code before child fields are initialized!",
            "If you omit `super(...)`, `javac` silently inserts `super()` (no-arg) as line 1 of every constructor that doesn't call `this(...)`.",
            ["Implicit `super()` insertion", "Top-down constructor chaining", "Danger of calling overridable methods in constructors"],
            "class A { A() { System.out.println(\"1. A\"); } }\nclass B extends A { B() { System.out.println(\"2. B\"); } }",
            ["Parent constructor ALWAYS finishes before child constructor body runs.", "If parent lacks a no-arg constructor, child MUST explicitly call `super(args)`.", "Never call non-final overridable methods inside a constructor."],
            ["Predictable, rock-solid initialization order."],
            ["Calling overridable methods from a parent constructor reads uninitialized child fields (`0`/`null`)."],
            ["Framework base classes", "Safe initialization patterns"],
        ),
        "diagram_caption": "Top-down constructor execution sequence from GrandParent to Parent to Child.",
        "example_code": """public class Main {
    static class GrandParent {
        GrandParent() { System.out.println("1. GrandParent()"); }
    }
    static class Parent extends GrandParent {
        Parent() { System.out.println("2. Parent()"); }
    }
    static class Child extends Parent {
        Child() { System.out.println("3. Child()"); }
    }

    public static void main(String[] args) {
        new Child();
    }
}""",
        "example_explanation": [
            {"line": "new Child();", "explanation": "Implicitly triggers super() up the chain to Object, then runs bodies top-down."},
        ],
        "example_output": "1. GrandParent()\n2. Parent()\n3. Child()",
        "real_world_app": "Understanding initialization order prevents NullPointerExceptions in UI/ORM base class constructors.",
        "practice": {
            "beginner": "Add a parameterized constructor to `Parent` and trace how `Child` passes arguments upward.",
            "intermediate": "Demonstrate the bug caused when `Parent()` calls an overridden `printValue()` before `Child.value` is assigned.",
            "advanced": "Combine static blocks, instance blocks, and inheritance in one class pair and verify the exact output order.",
        },
        "starter_code": """public class Main {
    static class A { A() { System.out.print("A->"); } }
    static class B extends A { B() { System.out.print("B"); } }
    public static void main(String[] args) { new B(); }
}""",
        "questions": [
            ("mcq", "beginner", "If `class C extends B` and `class B extends A`, in what order do constructors complete when calling `new C()`?", None, None, "Constructors always complete top-down: A, then B, then C.", [("C, B, A", False), ("A, B, C", True), ("B, A, C", False), ("Only C runs", False)]),
            ("true_false", "beginner", "If a subclass constructor does not explicitly write `super(...)` or `this(...)`, the compiler inserts `super()` automatically.", None, None, "javac inserts an implicit no-arg `super()` call.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class P { P(){ System.out.print(\"P\"); } }\n  static class C extends P { C(int x){ System.out.print(x); } }\n  public static void main(String[] a){ new C(7); }\n}", "P7", "C(7) calls implicit super() printing P, then prints 7.", []),
            ("concept", "intermediate", "Why is calling an overridable method inside a superclass constructor dangerous?", None, "KEYWORDS:uninitialized||KEYWORDS:subclass", "The subclass fields have not been initialized yet when the superclass constructor executes.", []),
            ("code_correction", "advanced", "Fix the compile error when `Base` only has `Base(int id)` and `Sub` has `Sub() {}`.", None, "Sub() { super(0); }||KEYWORDS:super(", "Explicitly invoke `super(someInt)` inside `Sub()`.", []),
        ],
    },
    {
        "number": 24,
        "module_number": 3,
        "unit_title": "Unit 3.2: Advanced Inheritance Mechanics",
        "slug": "object-root-class-tostring-equals-hashcode",
        "title": "The `Object` Root Class (`toString()`, `equals()`, `hashCode()`)",
        "estimated_minutes": 17,
        "story_text": "Every citizen in a country carries the same foundational passport structure even if their careers differ. In Java, `java.lang.Object` is that universal ancestor—every class automatically inherits `toString()`, `equals()`, and `hashCode()`.",
        "intro_text": "By default, `toString()` prints an ugly memory-hash string like `Student@4e25154f`, and `equals()` checks only pointer identity (`==`). Overriding `toString()`, `equals()`, and `hashCode()` properly makes your classes behave cleanly in logs, tests, Lists, and HashMaps.",
        "explanation": _exp(
            "`java.lang.Object` is the implicit root superclass of every Java class. Its key overridable methods are `toString()`, `equals(Object)`, and `hashCode()`.",
            "To give every object a standard string representation and value-based equality contract.",
            "Putting an object into a `HashSet` or `HashMap` breaks silently if you override `equals()` without overriding `hashCode()`!",
            "The hashCode-equals contract states: if `a.equals(b)` is true, `a.hashCode()` MUST equal `b.hashCode()`. Use `Objects.equals()` and `Objects.hash()` to implement them reliably.",
            ["`toString()` for readable diagnostics", "`equals(Object o)` for logical equality", "`hashCode()` for hash buckets", "`Objects.equals` / `Objects.hash`"],
            "@Override public boolean equals(Object o) { ... }\n@Override public int hashCode() { return Objects.hash(regNo); }",
            ["Always override `hashCode()` whenever you override `equals()`.", "Check `this == o` and `!(o instanceof MyClass)` inside `equals()`.", "`equals` parameter type MUST be `Object`, not `MyClass`, to truly override."],
            ["Readable logs and debugger views.", "Correct behavior in HashSet, HashMap, and `List.contains()`."],
            ["Forgetting `hashCode()` causes duplicate logical entries in HashSets."],
            ["Domain entities", "Cache keys", "Unit test assertions (`assertEquals`)"],
        ),
        "diagram_caption": "How every user class inherits Object's core methods and overrides them safely.",
        "example_code": """import java.util.HashSet;
import java.util.Objects;
import java.util.Set;

public class Main {
    static class StudentKey {
        private final String regNo;
        private final String name;

        StudentKey(String regNo, String name) {
            this.regNo = regNo;
            this.name = name;
        }

        @Override
        public String toString() {
            return "StudentKey[" + regNo + ": " + name + "]";
        }

        @Override
        public boolean equals(Object o) {
            if (this == o) return true;
            if (!(o instanceof StudentKey other)) return false;
            return Objects.equals(regNo, other.regNo);
        }

        @Override
        public int hashCode() {
            return Objects.hash(regNo);
        }
    }

    public static void main(String[] args) {
        Set<StudentKey> set = new HashSet<>();
        set.add(new StudentKey("24CS101", "Aarav"));
        set.add(new StudentKey("24CS101", "Aarav"));
        System.out.println("Set size: " + set.size());
        System.out.println(set);
    }
}""",
        "example_explanation": [
            {"line": "public boolean equals(Object o)", "explanation": "Compares logical registration numbers instead of memory addresses."},
            {"line": "public int hashCode()", "explanation": "Ensures equal StudentKeys land in the same HashSet bucket so size stays 1."},
        ],
        "example_output": "Set size: 1\n[StudentKey[24CS101: Aarav]]",
        "real_world_app": "JPA/Hibernate entities and Java collection keys depend strictly on consistent `equals()` and `hashCode()`.",
        "practice": {
            "beginner": "Override `toString()` on a `Book` class and print it directly with `System.out.println(book)`.",
            "intermediate": "Comment out `hashCode()` in the example and observe why `set.size()` changes from 1 to 2!",
            "advanced": "List all 5 mathematical properties of `equals()` (reflexive, symmetric, transitive, consistent, non-null).",
        },
        "starter_code": """public class Main {
    String code = "CS101";
    @Override public String toString() { return "Course(" + code + ")"; }
    public static void main(String[] args) { System.out.println(new Main()); }
}""",
        "questions": [
            ("mcq", "beginner", "Which class is the implicit root superclass of all classes in Java?", None, None, "`java.lang.Object` is the root of the Java class hierarchy.", [("java.lang.Class", False), ("java.lang.Object", True), ("java.lang.System", False), ("java.lang.Main", False)]),
            ("true_false", "beginner", "If `a.equals(b)` is true, Java requires `a.hashCode() == b.hashCode()` to also be true.", None, None, "That is the core hashCode-equals contract.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "Without overriding `toString()`, what does `System.out.println(obj)` print?", None, "KEYWORDS:classname,@,hex", "It prints `ClassName@hexHashCode` from `Object.toString()`.", []),
            ("code_correction", "intermediate", "Why doesn't `public boolean equals(Book b)` override `Object.equals`?", None, "Object||KEYWORDS:Object", "Because the parameter must be `Object`, not `Book`; otherwise it overloads instead of overriding.", []),
            ("concept", "advanced", "What happens in a `HashSet` if you override `equals()` without overriding `hashCode()`?", None, "KEYWORDS:duplicate||KEYWORDS:bucket", "Equal objects may have different hash codes, land in different buckets, and create duplicates.", []),
        ],
    },
    {
        "number": 25,
        "module_number": 3,
        "unit_title": "Unit 3.2: Advanced Inheritance Mechanics",
        "slug": "final-classes-and-final-methods",
        "title": "`final` Classes and `final` Methods (Preventing Inheritance & Overriding)",
        "estimated_minutes": 14,
        "story_text": "Imagine issuing an official university transcript: the paper format is sealed so nobody can photocopy and alter the security watermark (`final class`), and even on customizable templates, the signature verification formula cannot be changed (`final method`).",
        "intro_text": "While inheritance encourages extensibility, security and correctness sometimes demand locking a class or method so subclasses cannot alter critical behavior.",
        "explanation": _exp(
            "A `final` class cannot be subclassed (`extends` fails). A `final` method can be inherited by subclasses, but cannot be overridden.",
            "To guarantee security invariants, immutability, and safe template algorithms.",
            "For example, `java.lang.String` is `final` so no malicious subclass can pretend to be a String and mutate its characters after security checks!",
            "Declaring `final class X` stops inheritance completely. Declaring `final void step()` inside a non-final class lets subclasses extend the class while locking `step()`.",
            ["`final class` (no subclasses allowed)", "`final` method (no `@Override` allowed)", "Security & immutability guarantees"],
            "public final class SecurityToken { ... }\nclass BaseFlow { public final void verify() { ... } }",
            ["All methods in a `final` class are implicitly non-overridable.", "You cannot combine `abstract` and `final` on a class or method (contradictory).", "`private` and `static` methods cannot be overridden anyway."],
            ["Strong security and immutability guarantees.", "Enables JVM JIT inlining optimizations."],
            ["Harder to mock in legacy unit tests (though modern Mockito handles final classes)."],
            ["`java.lang.String`, `Integer`, `Math`", "Cryptographic & token helpers", "Template Method skeleton methods"],
        ),
        "diagram_caption": "Comparison of `final class` (blocks subclassing) vs `final method` (allows subclassing, blocks overriding).",
        "example_code": """public class Main {
    static class PaymentPipeline {
        public final void execute(double amount) {
            if (amount <= 0) {
                System.out.println("Rejected invalid amount");
                return;
            }
            charge(amount);
        }

        protected void charge(double amount) {
            System.out.println("Charged $" + amount);
        }
    }

    static class CardPipeline extends PaymentPipeline {
        @Override
        protected void charge(double amount) {
            System.out.println("Card gateway charged $" + amount);
        }
        // Attempting to override execute() would fail to compile!
    }

    public static void main(String[] args) {
        new CardPipeline().execute(120.0);
    }
}""",
        "example_explanation": [
            {"line": "public final void execute(double amount)", "explanation": "Locks the validation gate so no subclass can bypass `amount <= 0`."},
            {"line": "protected void charge(double amount)", "explanation": "Remains non-final so subclasses can customize only the payment step."},
        ],
        "example_output": "Card gateway charged $120.0",
        "real_world_app": "JDK core value classes (`String`, `LocalDate`, `Integer`) are `final` so their immutability can never be subverted by inheritance.",
        "practice": {
            "beginner": "Try extending `String` in Java and read the compiler error.",
            "intermediate": "Create an `abstract class Game` with a `final void play()` method calling abstract `start()`, `turn()`, `end()`.",
            "advanced": "Explain why `abstract final class` is illegal in Java.",
        },
        "starter_code": """public class Main {
    static final class ImmutableId { final String val = "ID-1"; }
    public static void main(String[] args) { System.out.println(new ImmutableId().val); }
}""",
        "questions": [
            ("mcq", "beginner", "Why is `java.lang.String` declared `final`?", None, None, "To prevent subclassing that could break String immutability and security assumptions.", [("To allow multiple inheritance", False), ("To prevent subclassing and protect immutability", True), ("Because it has no constructors", False), ("To make it mutable", False)]),
            ("true_false", "beginner", "A `final` method in a non-final class can still be called by subclasses.", None, None, "Subclasses inherit and can call `final` methods; they simply cannot override them.", [("True", True), ("False", False)]),
            ("code_correction", "intermediate", "Identify why this fails to compile: `abstract final class Shape {}`", None, "KEYWORDS:contradict||KEYWORDS:final,abstract", "`abstract` requires subclassing while `final` forbids subclassing—they cannot be combined.", []),
            ("output_prediction", "intermediate", "Can `class MyStr extends String {}` compile?", None, "No||KEYWORDS:no", "No, because `String` is a `final` class.", []),
            ("concept", "advanced", "When designing a Template Method class, why is the template algorithm method often marked `final`?", None, "KEYWORDS:override||KEYWORDS:order||KEYWORDS:invariant", "So subclasses can customize individual steps without breaking the fixed overall algorithm sequence or validation.", []),
        ],
    },
    {
        "number": 26,
        "module_number": 3,
        "unit_title": "Unit 3.2: Advanced Inheritance Mechanics",
        "slug": "composition-vs-inheritance",
        "title": "Composition vs. Inheritance (HAS-A vs. IS-A Design)",
        "estimated_minutes": 16,
        "story_text": "If you build a Car by inheriting from GasolineEngine (`class Car extends GasolineEngine`), what happens when the customer wants an Electric or Hybrid engine? You're stuck! Instead, if a Car *contains* an Engine (`private Engine engine`), you can swap engines effortlessly. That's 'Favor Composition Over Inheritance'.",
        "intro_text": "One of the most important architectural lessons in OOP is knowing when NOT to use inheritance. Composition (HAS-A) models part-whole and delegation relationships with far looser coupling.",
        "explanation": _exp(
            "Inheritance models a rigid compile-time IS-A relationship. Composition builds complex objects by holding references to smaller collaborating objects (HAS-A).",
            "To keep architectures flexible, testable, and resilient to change.",
            "Inheriting purely to reuse utility code leaks parent internals and creates fragile hierarchies.",
            "Instead of `extends Helper`, declare `private final Helper helper;` inside your class and delegate calls to it—allowing components to be swapped at runtime.",
            ["IS-A (extends / compile-time fixed)", "HAS-A (field reference / runtime swappable)", "Delegation", "Strategy pattern foundation"],
            "class Car {\n    private Engine engine; // HAS-A composition\n    Car(Engine engine) { this.engine = engine; }\n    void drive() { engine.run(); }\n}",
            ["Ask: 'Is B truly a specialization of A forever?' If not, use composition.", "Prefer composition + interfaces over deep inheritance chains.", "Dependency Injection is built on composition."],
            ["Swap implementations at runtime.", "Easy mocking in unit tests.", "No fragile base-class coupling."],
            ["Requires writing lightweight forwarding methods when exposing delegated operations."],
            ["Spring Boot dependency injection", "Game entity component systems", "Plugin architectures"],
        ),
        "diagram_caption": "Side-by-side comparison of rigid Inheritance (IS-A) vs flexible Composition (HAS-A).",
        "example_code": """public class Main {
    interface Engine { void ignite(); }
    static class PetrolEngine implements Engine {
        public void ignite() { System.out.println("Petrol engine roaring!"); }
    }
    static class ElectricMotor implements Engine {
        public void ignite() { System.out.println("Electric motor humming silently!"); }
    }

    static class Car {
        private Engine engine; // Composition (HAS-A)
        Car(Engine engine) { this.engine = engine; }
        void setEngine(Engine engine) { this.engine = engine; }
        void start() { engine.ignite(); }
    }

    public static void main(String[] args) {
        Car car = new Car(new PetrolEngine());
        car.start();
        car.setEngine(new ElectricMotor()); // Swapped at runtime!
        car.start();
    }
}""",
        "example_explanation": [
            {"line": "private Engine engine;", "explanation": "Car HAS-A Engine rather than extending a concrete engine class."},
            {"line": "car.setEngine(new ElectricMotor());", "explanation": "Demonstrates runtime flexibility impossible with static inheritance."},
        ],
        "example_output": "Petrol engine roaring!\nElectric motor humming silently!",
        "real_world_app": "Java's `BufferedReader` composes any `Reader` (`FileReader`, `InputStreamReader`) rather than subclassing every reader type.",
        "practice": {
            "beginner": "Identify whether each pair is IS-A or HAS-A: (Student, Address), (Manager, Employee), (Laptop, Battery).",
            "intermediate": "Refactor `class SecureLogger extends FileWriter` into composition holding a `Writer`.",
            "advanced": "Explain Joshua Bloch's 'Item 18: Favor composition over inheritance' using the `Properties extends Hashtable` historical mistake.",
        },
        "starter_code": """public class Main {
    static class Printer { void print(String s) { System.out.println(s); } }
    static class Report {
        private final Printer printer = new Printer();
        void publish() { printer.print("Report published via composition!"); }
    }
    public static void main(String[] args) { new Report().publish(); }
}""",
        "questions": [
            ("mcq", "beginner", "Which relationship does Composition model in OOP?", None, None, "Composition models a HAS-A (part-of / uses) relationship.", [("IS-A", False), ("HAS-A", True), ("COMPILE-WITH", False), ("STATIC-OF", False)]),
            ("true_false", "beginner", "With composition, a class can swap its collaborating implementation at runtime.", None, None, "Composition holds a reference that can be replaced at runtime.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "In the Car example, if `car.setEngine(new ElectricMotor())` runs before `car.start()`, what prints?", None, "Electric motor humming silently!", "Car delegates `start()` to its updated ElectricMotor instance.", []),
            ("concept", "intermediate", "Why is 'Favor composition over inheritance' a famous OOP guideline?", None, "KEYWORDS:coupling||KEYWORDS:flexib", "Composition lowers coupling, avoids fragile base classes, and allows runtime swapping.", []),
            ("code_correction", "advanced", "Should `Stack` extend `ArrayList` or compose a private `List`? State why.", None, "KEYWORDS:compose||KEYWORDS:encapsulation", "Compose a private `List`, because extending `ArrayList` leaks `add(index, item)` and breaks Stack's LIFO contract.", []),
        ],
    },
    {
        "number": 27,
        "module_number": 3,
        "unit_title": "Unit 3.2: Advanced Inheritance Mechanics",
        "slug": "sealed-classes-and-permits",
        "title": "Sealed Classes and `permits` (Modern Java Inheritance Control)",
        "estimated_minutes": 15,
        "story_text": "Before Java 17, inheritance was all-or-nothing: either ANY stranger could extend your class (`public class`), or NOBODY could (`final class`). Imagine a card payment system that only allows CreditCard, DebitCard, and UPI—nothing else! Sealed classes give you an exact VIP guest list via `permits`.",
        "intro_text": "Introduced in Java 17, `sealed` classes and interfaces let authors specify the exact finite set of subclasses allowed to extend or implement them—enabling safer domain models and exhaustive pattern matching.",
        "explanation": _exp(
            "A `sealed` class or interface uses the `permits` clause to list every permitted direct subclass or subinterface explicitly.",
            "To restrict inheritance to a known, closed set of domain variants without making the class completely `final`.",
            "In payment, AST, or Result (`Success`/`Error`) models, allowing arbitrary unknown subclasses breaks exhaustive handling.",
            "Every permitted subclass MUST declare one of three modifiers: `final` (no further extension), `sealed` (continues controlled extension), or `non-sealed` (reopens inheritance).",
            ["`sealed` modifier", "`permits` list", "Subclass choices: `final`, `sealed`, `non-sealed`"],
            "public sealed class Shape permits Circle, Rectangle {}\nfinal class Circle extends Shape {}\nnon-sealed class Rectangle extends Shape {}",
            ["Every permitted subclass must explicitly extend/implement the sealed type.", "Every permitted subclass must be `final`, `sealed`, or `non-sealed`.", "Permitted subclasses live in the same module (or same package in unnamed modules)."],
            ["Closed, self-documenting domain hierarchies.", "Works seamlessly with Java `switch` pattern matching."],
            ["Requires Java 17 or newer."],
            ["Algebraic Data Types (`Result<T>` = Success | Failure)", "Payment method hierarchies", "Compiler AST nodes"],
        ),
        "diagram_caption": "Sealed `Shape` hierarchy showing `final`, `sealed`, and `non-sealed` permitted subtypes.",
        "example_code": """public class Main {
    sealed interface PaymentResult permits Success, Declined {}

    static final class Success implements PaymentResult {
        final String txId;
        Success(String txId) { this.txId = txId; }
    }

    static final class Declined implements PaymentResult {
        final String reason;
        Declined(String reason) { this.reason = reason; }
    }

    public static void main(String[] args) {
        PaymentResult res = new Success("TX-778");
        if (res instanceof Success s) {
            System.out.println("Paid! Ref: " + s.txId);
        } else if (res instanceof Declined d) {
            System.out.println("Failed: " + d.reason);
        }
    }
}""",
        "example_explanation": [
            {"line": "sealed interface PaymentResult permits Success, Declined", "explanation": "Limits implementations strictly to Success and Declined."},
            {"line": "static final class Success", "explanation": "Fulfills the rule that every permitted subtype must be final, sealed, or non-sealed."},
        ],
        "example_output": "Paid! Ref: TX-778",
        "real_world_app": "Modern Java microservices model API outcomes (`Authorized`, `Expired`, `Invalid`) using sealed hierarchies.",
        "practice": {
            "beginner": "Name the three modifiers a subclass of a `sealed` class is allowed to use.",
            "intermediate": "Create a sealed class `Notification` permitting `Email` (final) and `Sms` (non-sealed).",
            "advanced": "Explain how sealed classes improve `switch` expressions in Java 21.",
        },
        "starter_code": """public class Main {
    sealed static class Vehicle permits Bike {}
    static final class Bike extends Vehicle { String type = "EV Bike"; }
    public static void main(String[] args) { System.out.println(new Bike().type); }
}""",
        "questions": [
            ("mcq", "beginner", "Which Java keyword lists the exact subclasses allowed to extend a `sealed` class?", None, None, "The `permits` keyword lists authorized direct subclasses.", [("allows", False), ("permits", True), ("grants", False), ("only", False)]),
            ("true_false", "beginner", "A subclass of a `sealed` class can omit `final`, `sealed`, and `non-sealed`.", None, None, "Every direct subclass of a sealed type must declare `final`, `sealed`, or `non-sealed`.", [("True", False), ("False", True)]),
            ("mcq", "intermediate", "Which Java LTS release stabilized `sealed` classes?", None, None, "Sealed classes became a standard feature in Java 17.", [("Java 8", False), ("Java 11", False), ("Java 17", True), ("Java 5", False)]),
            ("concept", "intermediate", "What does marking a permitted subclass `non-sealed` mean?", None, "KEYWORDS:open||KEYWORDS:extend", "It reopens that branch of the hierarchy so arbitrary classes can extend the `non-sealed` subclass.", []),
            ("code_correction", "advanced", "Fix `sealed class A permits B {} class B extends A {}` so it compiles.", None, "final class B||KEYWORDS:final,sealed,non-sealed", "Add `final`, `sealed`, or `non-sealed` to `class B`.", []),
        ],
    },
    {
        "number": 28,
        "module_number": 4,
        "unit_title": "Unit 4.1: Compile-Time Polymorphism",
        "slug": "introduction-to-polymorphism",
        "title": "Introduction to Polymorphism: One Interface, Many Forms",
        "estimated_minutes": 14,
        "story_text": "Think of a universal `Play` icon on your computer: when clicked on a song, it streams audio; on a movie, it renders video; on a slideshow, it advances slides. One uniform command triggers specialized behavior depending on the target object.",
        "intro_text": "Polymorphism ('many forms') is the third pillar of OOP. In Java it manifests in two distinct mechanisms: compile-time polymorphism (method overloading) and runtime polymorphism (method overriding via dynamic dispatch).",
        "explanation": _exp(
            "Polymorphism enables one method name or parent/interface reference to represent multiple distinct behaviors.",
            "To write generic, extensible code that works seamlessly with future types without modification.",
            "Without polymorphism, every time you add a new `Shape` or `PaymentMethod`, you'd have to edit giant `if/else` chains everywhere.",
            "Compile-time polymorphism selects the overloaded method signature during `javac` compilation. Runtime polymorphism uses the actual Heap object's class to dispatch overridden methods at execution time.",
            ["Compile-Time (Static Binding / Overloading)", "Runtime (Dynamic Binding / Overriding)", "Uniform caller contract"],
            "Shape s = new Circle();\ns.draw(); // Calls Circle.draw() polymorphically",
            ["Polymorphism requires either overloading (same name, diff params) or overriding (inheritance/interface).", "Method parameters determine compile-time choice; actual Heap object type determines runtime choice."],
            ["Follows the Open/Closed Principle.", "Cleaner, shorter caller code."],
            ["Dynamic dispatch adds minimal indirection (usually optimized away by JVM JIT)."],
            ["Plugin systems", "UI rendering loops", "Payment & notification gateways"],
        ),
        "diagram_caption": "Taxonomy splitting Polymorphism into Compile-Time Overloading and Runtime Overriding.",
        "example_code": """public class Main {
    static class Shape {
        void draw() { System.out.println("Drawing generic shape"); }
    }
    static class Circle extends Shape {
        @Override void draw() { System.out.println("Drawing Circle"); }
    }
    static class Square extends Shape {
        @Override void draw() { System.out.println("Drawing Square"); }
    }

    public static void main(String[] args) {
        Shape[] canvas = { new Circle(), new Square() };
        for (Shape s : canvas) {
            s.draw();
        }
    }
}""",
        "example_explanation": [
            {"line": "Shape[] canvas = { new Circle(), new Square() };", "explanation": "Stores distinct concrete subtypes uniformly under the Shape reference type."},
            {"line": "s.draw();", "explanation": "Triggers Circle.draw() then Square.draw() without any `if/else` checks."},
        ],
        "example_output": "Drawing Circle\nDrawing Square",
        "real_world_app": "GUI toolkits iterate over `Component[]` and call `component.render()` polymorphically on buttons, labels, and inputs.",
        "practice": {
            "beginner": "Add a `Triangle extends Shape` to the canvas array and run it.",
            "intermediate": "Distinguish compile-time vs runtime polymorphism in a brief comparison table.",
            "advanced": "Explain how polymorphism supports the Open/Closed Principle.",
        },
        "starter_code": """public class Main {
    static class Greeter { void greet() { System.out.println("Hello"); } }
    static class FormalGreeter extends Greeter { void greet() { System.out.println("Good evening"); } }
    public static void main(String[] args) { Greeter g = new FormalGreeter(); g.greet(); }
}""",
        "questions": [
            ("mcq", "beginner", "Which are the two forms of polymorphism in Java?", None, None, "Compile-time (overloading) and Runtime (overriding).", [("Encapsulation & Abstraction", False), ("Compile-time & Runtime", True), ("Stack & Heap", False), ("Public & Private", False)]),
            ("true_false", "beginner", "Method overloading is resolved at runtime by the JVM.", None, None, "Method overloading is resolved at compile time by `javac`.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class A { void f(){ System.out.print(\"1\"); } }\n  static class B extends A { void f(){ System.out.print(\"2\"); } }\n  public static void main(String[] a){ A x = new B(); x.f(); }\n}", "2", "Runtime polymorphism invokes B.f() because the Heap object is B.", []),
            ("concept", "intermediate", "What does the Greek word 'polymorphism' literally mean?", None, "KEYWORDS:many,forms", "Many forms.", []),
            ("code_correction", "advanced", "Why does `Shape s = new Circle();` compile when `Circle extends Shape`?", None, "KEYWORDS:upcast||KEYWORDS:is-a", "Upcasting from a subtype (`Circle`) to its supertype (`Shape`) is always implicitly safe because Circle IS-A Shape.", []),
        ],
    },
    {
        "number": 29,
        "module_number": 4,
        "unit_title": "Unit 4.1: Compile-Time Polymorphism",
        "slug": "method-overloading-compile-time",
        "title": "Method Overloading (Compile-Time / Static Binding)",
        "estimated_minutes": 15,
        "story_text": "Think of `System.out.println(...)`: you can pass it an `int`, a `double`, a `boolean`, or a `String`, and it works seamlessly every time! You don't have to memorize `printInt`, `printDouble`, and `printString` because Java lets one method name wear multiple parameter signatures.",
        "intro_text": "Method overloading defines two or more methods in the same class (or inherited scope) sharing the exact same name but differing in parameter count, parameter types, or parameter order.",
        "explanation": _exp(
            "Method overloading allows multiple methods with the same name as long as their parameter lists (arity, types, or order) are distinct.",
            "To provide clean, intuitive APIs for operations that accept varied inputs.",
            "Forcing callers to remember `addTwoInts`, `addThreeInts`, `addDoubles` clutters code unnecessarily.",
            "During compilation, `javac` inspects the compile-time types and count of arguments at the call site and binds directly to the matching signature.",
            ["Same method name", "Different parameter count, types, or order", "Return type alone CANNOT distinguish overloads"],
            "int add(int a, int b) { return a + b; }\ndouble add(double a, double b) { return a + b; }\nint add(int a, int b, int c) { return a + b + c; }",
            ["Parameter list MUST differ (type, count, or order of types).", "Changing ONLY the return type causes a duplicate-method compile error.", "Overloaded methods may have different return types and access modifiers if parameters differ."],
            ["Natural, readable APIs (`PrintStream.println`, `String.valueOf`).", "Zero runtime dispatch overhead."],
            ["Too many similar overloads can become ambiguous when passing `null` or numeric literals."],
            ["`Math.abs(int/long/float/double)`", "`Arrays.sort(...)`", "Search filters with optional parameters"],
        ),
        "diagram_caption": "Compile-time static binding across overloaded `add(...)` signatures in Calculator.",
        "example_code": """public class Main {
    static class Calculator {
        int add(int a, int b) {
            return a + b;
        }
        int add(int a, int b, int c) {
            return a + b + c;
        }
        double add(double a, double b) {
            return a + b;
        }
    }

    public static void main(String[] args) {
        Calculator calc = new Calculator();
        System.out.println("2 ints: " + calc.add(4, 6));
        System.out.println("3 ints: " + calc.add(1, 2, 3));
        System.out.println("2 doubles: " + calc.add(2.5, 3.75));
    }
}""",
        "example_explanation": [
            {"line": "calc.add(4, 6)", "explanation": "Bound at compile time to `add(int, int)`."},
            {"line": "calc.add(2.5, 3.75)", "explanation": "Bound at compile time to `add(double, double)`."},
        ],
        "example_output": "2 ints: 10\n3 ints: 6\n2 doubles: 6.25",
        "real_world_app": "Java's `String.indexOf` is overloaded for `int ch`, `String str`, and `(String str, int fromIndex)`.",
        "practice": {
            "beginner": "Write overloaded `area()` methods for a circle (`double r`) and rectangle (`double w, double h`).",
            "intermediate": "Test adding `double add(int a, int b)` alongside `int add(int a, int b)` and read the compiler error.",
            "advanced": "Explain why `void log(String msg, int code)` and `void log(int code, String msg)` are valid overloads, yet can hurt ergonomics.",
        },
        "starter_code": """public class Main {
    static void show(int x) { System.out.println("int: " + x); }
    static void show(String s) { System.out.println("String: " + s); }
    public static void main(String[] args) { show(10); show("OOP"); }
}""",
        "questions": [
            ("mcq", "beginner", "Which factor CANNOT be used alone to overload a method in Java?", None, None, "Return type alone cannot distinguish overloaded methods.", [("Number of parameters", False), ("Parameter data types", False), ("Return type alone", True), ("Parameter order of distinct types", False)]),
            ("true_false", "beginner", "`System.out.println()` is an example of method overloading in the Java standard library.", None, None, "`PrintStream` defines many overloaded `println` signatures.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static void f(int a){ System.out.print(\"I\"); }\n  static void f(double a){ System.out.print(\"D\"); }\n  public static void main(String[] args){ f(5); f(5.0); }\n}", "ID", "5 matches int and 5.0 matches double.", []),
            ("code_correction", "intermediate", "Why does having both `int sum(int a, int b)` and `double sum(int a, int b)` fail?", None, "KEYWORDS:parameter||KEYWORDS:signature||KEYWORDS:return", "Both have identical parameter lists `(int, int)`; return type alone does not create a valid overload.", []),
            ("concept", "advanced", "Is method overloading an example of static binding or dynamic binding?", None, "static binding||KEYWORDS:static", "Static (compile-time) binding.", []),
        ],
    },
    {
        "number": 30,
        "module_number": 4,
        "unit_title": "Unit 4.1: Compile-Time Polymorphism",
        "slug": "overload-resolution-varargs-type-promotion",
        "title": "Method Overloading Resolution, Varargs, and Type Promotion",
        "estimated_minutes": 15,
        "story_text": "When you call a helpdesk looking for a Java specialist, the operator first checks if an exact Java specialist is free. If not, they widen to a general OOP engineer, then a contractor, and finally a multi-purpose generalist. Java's compiler follows a strict 4-step priority ladder when picking an overloaded method.",
        "intro_text": "What happens if you pass an `int` to a class that only has `long`, `Integer`, and `int...` overloads? Mastering Java's overload resolution precedence avoids surprises and ambiguous-call compiler errors.",
        "explanation": _exp(
            "Overload resolution selects the most specific compatible method using a strict priority order: 1) Exact match, 2) Primitive widening, 3) Autoboxing/unboxing, 4) Varargs (`T...`).",
            "To guarantee deterministic, backward-compatible method resolution.",
            "Passing `null` or mixing widened primitives can trigger 'reference to method is ambiguous' errors if you don't know the rules.",
            "Java evaluates steps 1 -> 2 -> 3 -> 4 in order. It never skips straight to boxing if widening succeeds, and varargs is always the last resort. Note: Java will NOT widen AND box in one step (e.g., `int` -> `Long` fails).",
            ["1. Exact Match", "2. Widening (`int -> long -> double`)", "3. Autoboxing (`int -> Integer`)", "4. Varargs (`int... nums`)"],
            "void test(long x) {}\nvoid test(Integer x) {}\nvoid test(int... x) {}\ntest(5); // Calls test(long) via widening!",
            ["Varargs (`T...`) must be the LAST parameter in a method signature.", "At most one varargs parameter per method.", "Passing `null` to two sibling reference overloads (`f(String)` and `f(Integer)`) is a compile-time ambiguity error."],
            ["Predictable backward compatibility when varargs was added in Java 5."],
            ["Ambiguous overloads with `f(int, double)` and `f(double, int)` when called as `f(1, 2)`."],
            ["Flexible logging (`log(String fmt, Object... args)`)", "Math sum helpers (`sum(int... nums)`)"],
        ),
        "diagram_caption": "4-step overload resolution precedence ladder in `javac`.",
        "example_code": """public class Main {
    static void pick(long x) { System.out.println("1. Widened to long"); }
    static void pick(Integer x) { System.out.println("2. Autoboxed to Integer"); }
    static void pick(int... x) { System.out.println("3. Varargs"); }

    static int sumAll(int... numbers) {
        int total = 0;
        for (int n : numbers) total += n;
        return total;
    }

    public static void main(String[] args) {
        pick(42); // Exact int missing -> chooses widening (long) over boxing/varargs
        System.out.println("Varargs sum: " + sumAll(10, 20, 30, 40));
    }
}""",
        "example_explanation": [
            {"line": "pick(42);", "explanation": "No exact `pick(int)` exists, so widening (`long`) wins over boxing (`Integer`) and varargs (`int...`)."},
            {"line": "int... numbers", "explanation": "Varargs accepts 0 or more ints and treats them as an array inside the method."},
        ],
        "example_output": "1. Widened to long\nVarargs sum: 100",
        "real_world_app": "`String.format(String format, Object... args)` uses varargs to accept any number of template arguments.",
        "practice": {
            "beginner": "Write a varargs method `average(double... values)` handling empty input gracefully.",
            "intermediate": "Remove `pick(long)` and check whether `pick(42)` chooses `Integer` or `int...`.",
            "advanced": "Demonstrate why `void m(int a, double b)` + `void m(double a, int b)` causes an ambiguous call for `m(1, 2)`.",
        },
        "starter_code": """public class Main {
    static void log(String prefix, int... nums) {
        System.out.println(prefix + " count=" + nums.length);
    }
    public static void main(String[] args) { log("Values", 1, 2, 3); }
}""",
        "questions": [
            ("mcq", "beginner", "If `void f(long x)`, `void f(Integer x)`, and `void f(int... x)` exist, which runs for `f(10)`?", None, None, "Widening (`int -> long`) has higher priority than autoboxing and varargs.", [("f(Integer)", False), ("f(long)", True), ("f(int...)", False), ("Compile error", False)]),
            ("true_false", "beginner", "A Java method can declare two varargs parameters like `void f(int... a, String... b)`.", None, None, "A method may have at most ONE varargs parameter, and it must be last.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static void f(Integer x){ System.out.print(\"Box\"); }\n  static void f(int... x){ System.out.print(\"Var\"); }\n  public static void main(String[] a){ f(7); }\n}", "Box", "Autoboxing beats varargs when no exact or widened match exists.", []),
            ("code_correction", "intermediate", "Fix the varargs position error: `void log(String... msgs, int level) {}`", None, "void log(int level, String... msgs)||KEYWORDS:int level, String... msgs", "Move varargs `String... msgs` to the end of the parameter list.", []),
            ("concept", "advanced", "Why does `void g(String s)` + `void g(Integer i)` fail to compile when called as `g(null)`?", None, "ambiguous||KEYWORDS:ambigu", "Both String and Integer match `null` equally with no subtype relationship between them, causing ambiguity.", []),
        ],
    },
    {
        "number": 31,
        "module_number": 4,
        "unit_title": "Unit 4.2: Runtime Polymorphism",
        "slug": "method-overriding-and-rules",
        "title": "Method Overriding (`@Override`) and Rules of Overriding",
        "estimated_minutes": 16,
        "story_text": "Every restaurant franchise follows the same `prepareOrder()` contract, but the Pizza branch bakes dough while the Sushi branch rolls rice. Each specialized subclass overrides the parent method with its own implementation while keeping the exact same method name and parameters.",
        "intro_text": "Method overriding lets a subclass provide a specific implementation of an inherited instance method. Using `@Override` instructs `javac` to verify you actually matched the parent signature instead of accidentally overloading.",
        "explanation": _exp(
            "Method overriding redefines an inherited non-static, non-final, non-private parent method in a subclass with the same name and parameter list.",
            "To customize inherited behavior for a specific subclass while keeping a unified parent API.",
            "Without `@Override`, a tiny parameter typo silently creates a brand-new overloaded method and breaks polymorphism.",
            "The overriding method must keep the same parameter list, compatible return type, equal or wider access visibility, and cannot throw broader checked exceptions.",
            ["`@Override` annotation", "Same signature", "Visibility >= parent visibility", "Checked exceptions <= parent exceptions"],
            "class Payment { public void process(double amt) { ... } }\nclass UpiPayment extends Payment {\n    @Override public void process(double amt) { ... }\n}",
            ["Access modifier CANNOT be made more restrictive (e.g., `public` -> `protected` fails).", "`private`, `static`, and `final` methods CANNOT be overridden.", "Always annotate overridden methods with `@Override`."],
            ["Safe compile-time verification via `@Override`.", "Preserves Liskov Substitution contracts."],
            ["Forgetting visibility or exception rules causes compile errors."],
            ["Custom `toString()` / `equals()`", "Payment/shipping provider implementations"],
        ),
        "diagram_caption": "Method overriding contract between parent `Payment` and child `UpiPayment`.",
        "example_code": """public class Main {
    static class Notification {
        public void send(String msg) {
            System.out.println("Generic: " + msg);
        }
    }

    static class PushNotification extends Notification {
        @Override
        public void send(String msg) {
            System.out.println("Push Alert -> " + msg);
        }
    }

    public static void main(String[] args) {
        Notification n = new PushNotification();
        n.send("Quiz graded!");
    }
}""",
        "example_explanation": [
            {"line": "@Override", "explanation": "Compiler verifies `send(String)` actually exists in Notification."},
            {"line": "public void send(String msg)", "explanation": "Matches signature and preserves `public` visibility."},
        ],
        "example_output": "Push Alert -> Quiz graded!",
        "real_world_app": "Spring Boot `UserDetailsService` and custom exception handlers rely on clean method overriding.",
        "practice": {
            "beginner": "Override `speak()` in `Cat extends Animal` with `@Override`.",
            "intermediate": "Try narrowing `public void send(String)` to `protected` in the subclass and read the compiler error.",
            "advanced": "Explain why `@Override` catches the `equals(MyClass)` mistake immediately.",
        },
        "starter_code": """public class Main {
    static class Base { void greet() { System.out.println("Hi"); } }
    static class Sub extends Base { @Override void greet() { System.out.println("Hello!"); } }
    public static void main(String[] args) { new Sub().greet(); }
}""",
        "questions": [
            ("mcq", "beginner", "If a parent method is `protected void run()`, which access modifier is ILLEGAL when overriding it in a subclass?", None, None, "Overriding cannot reduce visibility; `private` is narrower than `protected`.", [("public", False), ("protected", False), ("private", True), ("None of these", False)]),
            ("true_false", "beginner", "The `@Override` annotation is mandatory for overriding to work at runtime.", None, None, "It is optional, though strongly recommended so `javac` catches signature typos.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "Can a subclass override a `private` method of its parent class?", None, "No||KEYWORDS:no", "No—private methods are invisible to subclasses, so writing the same signature just defines an unrelated new method.", []),
            ("code_correction", "intermediate", "Fix the accidental overload bug: `@Override public boolean equals(User u) { return true; }`", None, "Object||KEYWORDS:Object", "Change parameter `User u` to `Object u`.", []),
            ("concept", "advanced", "Why does `@Override` exist if Java already dispatches overridden methods without it?", None, "KEYWORDS:compile||KEYWORDS:typo||KEYWORDS:signature", "To make `javac` verify at compile time that the method genuinely overrides a supertype method.", []),
        ],
    },
    {
        "number": 32,
        "module_number": 4,
        "unit_title": "Unit 4.2: Runtime Polymorphism",
        "slug": "dynamic-method-dispatch-runtime-binding",
        "title": "Dynamic Method Dispatch and Runtime Binding",
        "estimated_minutes": 16,
        "story_text": "Imagine holding a generic 'Ticket' envelope in your hand. You don't know until you open it at the gate whether inside is a Concert Pass or a Train Ticket. In Java, the variable type (`Notification n`) is the envelope, while the actual object on the Heap (`new EmailAlert()`) determines which overridden method runs at runtime.",
        "intro_text": "Dynamic Method Dispatch is the JVM mechanism that resolves overridden method calls at runtime based on the actual object type on the Heap rather than the compile-time reference variable type.",
        "explanation": _exp(
            "Dynamic Method Dispatch (late/runtime binding) resolves which overridden instance method implementation to execute at runtime by inspecting the actual Heap object.",
            "To allow caller code written against a base type to behave differently for any concrete subtype supplied at runtime.",
            "Without dynamic dispatch, `Parent ref = new Child(); ref.action();` would always run `Parent.action()`, making runtime polymorphism impossible.",
            "Compile-time checks that `action()` exists on the reference type (`Parent`). At runtime, the JVM follows the object's class pointer (vtable) on the Heap to invoke `Child.action()`. Note: fields are NOT dispatched dynamically—only instance methods!",
            ["Compile-time Reference Type (determines what compiles)", "Runtime Heap Object Type (determines which override runs)", "Virtual Method Table (vtable)", "Fields stay statically bound!"],
            "Animal a = getRandomAnimal(); // could be Dog or Cat\na.makeSound(); // JVM dispatches to actual object's class!",
            ["Reference type controls WHICH methods you are allowed to call at compile time.", "Heap object type controls WHICH overridden body executes at runtime.", "Instance fields and `static` methods use static binding (reference type), NOT dynamic dispatch."],
            ["Decouples callers from concrete implementations.", "Supports pluggable architectures and dependency injection."],
            ["Fields accessed directly on a parent reference read the parent's field, not a hiding child field."],
            ["Strategy & State patterns", "Plugin loaders", "DAO / Repository implementations"],
        ),
        "diagram_caption": "Stack reference vs Heap object class pointer during Dynamic Method Dispatch.",
        "example_code": """public class Main {
    static class DiscountPolicy {
        String label = "Base";
        double apply(double price) { return price; }
    }
    static class StudentDiscount extends DiscountPolicy {
        String label = "Student 20%";
        @Override
        double apply(double price) { return price * 0.80; }
    }

    public static void main(String[] args) {
        DiscountPolicy policy = new StudentDiscount();
        System.out.println("Applied price: " + policy.apply(1000)); // Dynamic dispatch -> 800.0
        System.out.println("Field (static bind): " + policy.label); // Reads DiscountPolicy.label -> Base
    }
}""",
        "example_explanation": [
            {"line": "policy.apply(1000)", "explanation": "Dispatched dynamically to `StudentDiscount.apply()`, returning 800.0."},
            {"line": "policy.label", "explanation": "Fields are NOT polymorphic; `policy.label` reads `DiscountPolicy.label` ('Base')."},
        ],
        "example_output": "Applied price: 800.0\nField (static bind): Base",
        "real_world_app": "E-commerce checkout applies `DiscountPolicy` dynamically based on user tier at runtime.",
        "practice": {
            "beginner": "Predict the output when `Parent p = new Child();` calls an overridden method.",
            "intermediate": "Show what happens if `Child` adds a brand-new method `extra()` and you try `p.extra()` through a `Parent` reference.",
            "advanced": "Explain why accessing fields directly rather than getter methods breaks polymorphism.",
        },
        "starter_code": """public class Main {
    static class Alert { void ping() { System.out.println("Alert"); } }
    static class Sms extends Alert { @Override void ping() { System.out.println("SMS!"); } }
    public static void main(String[] args) { Alert a = new Sms(); a.ping(); }
}""",
        "questions": [
            ("mcq", "beginner", "During Dynamic Method Dispatch, what determines WHICH overridden instance method executes?", None, None, "The actual runtime object type on the Heap determines the overridden method.", [("The variable's declared reference type", False), ("The actual Heap object type at runtime", True), ("Alphabetical order", False), ("The import order", False)]),
            ("true_false", "beginner", "Instance fields (variables) in Java undergo dynamic method dispatch just like overridden methods.", None, None, "Fields are statically bound to the reference type, not dynamically dispatched.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What is printed?", "public class Main {\n  static class A { int v=1; int f(){return 10;} }\n  static class B extends A { int v=2; int f(){return 20;} }\n  public static void main(String[] a){ A x = new B(); System.out.println(x.v + \"-\" + x.f()); }\n}", "1-20", "Field x.v uses reference type A (1), while method x.f() dynamically dispatches to B (20).", []),
            ("code_correction", "intermediate", "Why won't `Animal a = new Dog(); a.wagTail();` compile if `wagTail()` is only on `Dog`?", None, "KEYWORDS:reference||KEYWORDS:Animal", "At compile time, `javac` checks methods against the reference type `Animal`, which doesn't declare `wagTail()`.", []),
            ("concept", "advanced", "Which internal JVM structure enables fast dynamic dispatch of virtual methods?", None, "vtable||KEYWORDS:vtable||KEYWORDS:virtual method table", "The Virtual Method Table (vtable) on each class metadata.", []),
        ],
    },
    {
        "number": 33,
        "module_number": 4,
        "unit_title": "Unit 4.2: Runtime Polymorphism",
        "slug": "upcasting-downcasting-instanceof",
        "title": "Upcasting, Downcasting, and the `instanceof` Operator",
        "estimated_minutes": 15,
        "story_text": "Treating a Pediatrician as a Doctor is always safe—every Pediatrician IS a Doctor (Upcasting). However, assuming any random Doctor in a hospital is a Neurosurgeon without checking their badge first can fail catastrophically (unsafe Downcasting). Checking their badge (`instanceof`) keeps it safe.",
        "intro_text": "Upcasting widens a subclass reference to a superclass/interface implicitly. Downcasting narrows a parent reference back to a specific subclass explicitly—and should always be guarded with `instanceof` (or Java 16+ pattern matching) to avoid `ClassCastException`.",
        "explanation": _exp(
            "Upcasting assigns a subclass object to a superclass reference implicitly. Downcasting explicitly casts a superclass reference back to a subclass `(SubClass) ref`.",
            "To write general collections/APIs (upcasting) while safely accessing specialized subtype features when truly needed (guarded downcasting).",
            "Blindly downcasting throws `ClassCastException` at runtime if the actual Heap object is a different sibling subtype.",
            "Always verify with `if (obj instanceof SubClass sub)` (Java 16+ pattern matching binds `sub` automatically) before accessing subtype-only methods.",
            ["Upcasting (implicit, always safe)", "Downcasting (explicit, can throw ClassCastException)", "`instanceof` type check", "Pattern matching `instanceof` (Java 16+)"],
            "Animal a = new Dog(); // Upcast\nif (a instanceof Dog d) {\n    d.fetch(); // Safe pattern-matched downcast\n}",
            ["`null instanceof Anything` always evaluates to `false`.", "Avoid excessive `instanceof` chains—prefer polymorphic methods when possible."],
            ["Safe runtime type inspection.", "Concise code with Java 16+ pattern matching `instanceof`."],
            ["Overusing `instanceof` instead of polymorphism is a classic OOP code smell."],
            ["Implementing `equals(Object o)`", "Event handler routing", "Legacy API interop"],
        ),
        "diagram_caption": "Flow from safe implicit Upcasting through `instanceof` guard to Downcasting.",
        "example_code": """public class Main {
    static class Device { String id = "D-1"; }
    static class Laptop extends Device { void compile() { System.out.println("Compiling Java..."); } }
    static class Tablet extends Device { void sketch() { System.out.println("Sketching..."); } }

    static void inspect(Device d) {
        if (d instanceof Laptop lap) {
            lap.compile();
        } else if (d instanceof Tablet tab) {
            tab.sketch();
        }
    }

    public static void main(String[] args) {
        Device d1 = new Laptop(); // Upcasting
        Device d2 = new Tablet(); // Upcasting
        inspect(d1);
        inspect(d2);
    }
}""",
        "example_explanation": [
            {"line": "Device d1 = new Laptop();", "explanation": "Upcasting: implicit and always safe."},
            {"line": "if (d instanceof Laptop lap)", "explanation": "Pattern matching checks type and binds `lap` safely in one step."},
        ],
        "example_output": "Compiling Java...\nSketching...",
        "real_world_app": "Every robust `equals(Object o)` implementation begins with `if (!(o instanceof MyType other)) return false;`.",
        "practice": {
            "beginner": "Upcast a `Circle` into `Shape` and verify `s instanceof Circle` prints `true`.",
            "intermediate": "Write an unsafe cast `Device d = new Tablet(); Laptop l = (Laptop) d;` and observe `ClassCastException`.",
            "advanced": "Explain when `instanceof` is justified vs when adding a polymorphic method on the base class is better.",
        },
        "starter_code": """public class Main {
    static class A {}
    static class B extends A { void hello() { System.out.println("B!"); } }
    public static void main(String[] args) {
        A obj = new B();
        if (obj instanceof B b) b.hello();
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which exception is thrown at runtime by an invalid downcast such as `(Dog) new Cat()`?", None, None, "An invalid cast throws `ClassCastException`.", [("NullPointerException", False), ("ClassCastException", True), ("ArithmeticException", False), ("IOException", False)]),
            ("true_false", "beginner", "Upcasting from a subclass to its superclass requires an explicit cast operator in Java.", None, None, "Upcasting is automatic/implicit.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What does `String s = null; System.out.println(s instanceof String);` print?", None, "false", "`null instanceof AnyType` is always `false` in Java.", []),
            ("code_correction", "intermediate", "Guard this unsafe cast with `instanceof`: `Dog d = (Dog) animal;`", None, "if (animal instanceof Dog d)||KEYWORDS:instanceof", "Wrap with `if (animal instanceof Dog d)` (or check before casting).", []),
            ("concept", "advanced", "Why are long `if (x instanceof A) ... else if (x instanceof B)` ladders discouraged in OOP?", None, "KEYWORDS:polymorphism||KEYWORDS:open", "They violate Open/Closed and should usually be replaced with a polymorphic method on the base type.", []),
        ],
    },
    {
        "number": 34,
        "module_number": 4,
        "unit_title": "Unit 4.2: Runtime Polymorphism",
        "slug": "covariant-return-types-static-hiding",
        "title": "Covariant Return Types and Static Method Hiding",
        "estimated_minutes": 14,
        "story_text": "If a general VehicleFactory promises to `create()` a Vehicle, a specialized CarFactory that returns a `Car` still fulfills that promise—because every Car IS a Vehicle! Meanwhile, if both parent and child define a `static` method with the same name, there is no dynamic dispatch: the child merely hides the parent's static method.",
        "intro_text": "Two subtler rules around inheritance and polymorphism trip up many Java developers: covariant return types (valid overriding!) and static method hiding (NOT overriding!).",
        "explanation": _exp(
            "A covariant return type allows an overriding method to declare a subtype of the parent method's return type. Static method hiding occurs when a subclass declares a `static` method matching a parent `static` method.",
            "To let specialized subclasses return more specific types cleanly without forcing callers to cast, and to clarify why `static` methods never dispatch dynamically.",
            "Confusing static hiding with overriding causes hard-to-spot bugs when invoking static methods through a parent reference.",
            "Covariant return works for reference subtypes (not primitives). Static methods belong to the class, so `Parent ref = new Child(); ref.staticMethod()` ALWAYS calls `Parent.staticMethod()`!",
            ["Covariant Return Type (subtype return on `@Override`)", "Static Method Hiding (resolved by reference type)", "`@Override` forbids annotating static methods"],
            "class ShapeFactory { Shape create() { return new Shape(); } }\nclass CircleFactory extends ShapeFactory {\n    @Override Circle create() { return new Circle(); }\n}",
            ["Covariant return applies only to reference types, NOT primitives (`int` -> `long` is invalid).", "Putting `@Override` on a `static` method fails compilation.", "Always invoke static methods via `ClassName.method()` so hiding isn't confusing."],
            ["Eliminates awkward casts on specialized factory/builder returns."],
            ["Mixing static method calls on instance variables misleads readers."],
            ["Factory Method pattern", "Fluent `clone()` / builder subclasses"],
        ),
        "diagram_caption": "Covariant return types (polymorphic) contrasted with static method hiding (statically bound).",
        "example_code": """public class Main {
    static class Animal {}
    static class Dog extends Animal { void bark() { System.out.println("Woof!"); } }

    static class AnimalShelter {
        Animal adopt() { return new Animal(); }
        static void info() { System.out.println("General Shelter"); }
    }

    static class DogShelter extends AnimalShelter {
        @Override
        Dog adopt() { return new Dog(); } // Covariant return type!
        static void info() { System.out.println("Dog Shelter"); } // Method hiding, NOT override
    }

    public static void main(String[] args) {
        DogShelter ds = new DogShelter();
        Dog d = ds.adopt(); // No cast needed!
        d.bark();

        AnimalShelter ref = new DogShelter();
        ref.info(); // Calls AnimalShelter.info() (static hiding!)
    }
}""",
        "example_explanation": [
            {"line": "@Override Dog adopt()", "explanation": "Valid covariant return because `Dog` IS-A `Animal`."},
            {"line": "ref.info();", "explanation": "Prints 'General Shelter' because static methods bind to the reference type `AnimalShelter`."},
        ],
        "example_output": "Woof!\nGeneral Shelter",
        "real_world_app": "Subclassed builders (`ConcreteBuilder extends BaseBuilder`) use covariant returns so `.build()` returns the concrete product directly.",
        "practice": {
            "beginner": "Try putting `@Override` above `static void info()` in `DogShelter` and observe the compiler error.",
            "intermediate": "Show why overriding `int getVal()` with `long getVal()` fails (primitives are not covariant).",
            "advanced": "Design a `DocumentBuilder` -> `PdfBuilder` using covariant return types.",
        },
        "starter_code": """public class Main {
    static class A { static void hi(){ System.out.println("A"); } }
    static class B extends A { static void hi(){ System.out.println("B"); } }
    public static void main(String[] args) { A ref = new B(); ref.hi(); }
}""",
        "questions": [
            ("mcq", "beginner", "What is printed when `Parent p = new Child(); p.statMethod();` runs, where both classes define `static void statMethod()`?", None, None, "Static methods use static hiding and bind to the reference type `Parent`.", [("Child's static method", False), ("Parent's static method", True), ("Both run", False), ("Compile error", False)]),
            ("true_false", "beginner", "You can place `@Override` on a `static` method in Java.", None, None, "Static methods cannot be overridden, so `@Override` fails compilation.", [("True", False), ("False", True)]),
            ("mcq", "intermediate", "If `Parent` declares `Number getValue()`, which return type is a valid covariant override in `Child`?", None, None, "`Integer` is a subclass of `Number`.", [("Object", False), ("Integer", True), ("String", False), ("int", False)]),
            ("output_prediction", "intermediate", "Does `class Sub extends Super { @Override double calc() { return 1; } }` compile if `Super` has `int calc()`?", None, "No||KEYWORDS:no", "No—covariant returns apply only to reference types, not primitives.", []),
            ("concept", "advanced", "What is the key benefit of covariant return types in factory classes?", None, "KEYWORDS:cast||KEYWORDS:specific", "Callers of the subclass factory receive the specific subtype directly without manual downcasting.", []),
        ],
    },
    {
        "number": 35,
        "module_number": 4,
        "unit_title": "Unit 4.2: Runtime Polymorphism",
        "slug": "polymorphic-collections-design-patterns-preview",
        "title": "Object Equality, Polymorphic Collections, and Design Patterns Preview",
        "estimated_minutes": 16,
        "story_text": "An airport baggage belt doesn't care whether a bag is a backpack, hard-shell suitcase, or guitar case—as long as every item implements `Checkable`, one unified conveyor loop scans, weighs, and routes them all without special `if` branches.",
        "intro_text": "Polymorphism truly shines when combined with Java Collections (`List<Shape>`, `Map<String, PaymentStrategy>`). This lesson shows how polymorphic collections replace brittle conditionals and pave the way for classic OOP design patterns like Strategy and Command.",
        "explanation": _exp(
            "Polymorphic collections store heterogeneous concrete objects under a shared supertype or interface so uniform loops can process them cleanly.",
            "To eliminate branching `switch`/`if` code and enable extensible plugin/strategy architectures.",
            "Adding a 6th export format (CSV, PDF, XLSX, JSON, XML, YAML) shouldn't require editing existing exporter controller code.",
            "Store `List<Exporter>` or `Map<String, Exporter>` keyed by format name. Look up the strategy and call `exporter.export(data)` polymorphically.",
            ["`List<SuperType>`", "`Map<String, Strategy>` dispatch", "Open/Closed Principle", "Strategy Pattern preview"],
            "Map<String, ExportStrategy> exporters = Map.of(\"csv\", new CsvExporter(), \"json\", new JsonExporter());\nexporters.get(fmt).export(data);",
            ["Program to the interface (`List<Shape>`, not `ArrayList<Circle>`) in APIs.", "Ensure collection elements implement `equals`/`hashCode` if stored in Sets or checked with `.contains()`."],
            ["Zero `if/else` explosion as new variants are added.", "Each strategy can be unit tested independently."],
            ["Requires clear interface design upfront."],
            ["Report exporters (CSV / Excel in OOPsVerse)", "Payment gateways", "Rule engines"],
        ),
        "diagram_caption": "Processing heterogeneous subtypes uniformly through a polymorphic `List<Shape>` loop.",
        "example_code": """import java.util.List;

public class Main {
    interface TaxRule {
        double compute(double amount);
    }
    static class StandardTax implements TaxRule {
        public double compute(double amount) { return amount * 0.18; }
    }
    static class EssentialTax implements TaxRule {
        public double compute(double amount) { return amount * 0.05; }
    }

    public static void main(String[] args) {
        List<TaxRule> cartRules = List.of(new StandardTax(), new EssentialTax());
        double totalTax = 0;
        for (TaxRule rule : cartRules) {
            totalTax += rule.compute(1000);
        }
        System.out.println("Total Tax: $" + totalTax);
    }
}""",
        "example_explanation": [
            {"line": "List<TaxRule> cartRules", "explanation": "Holds multiple concrete tax implementations under one interface."},
            {"line": "rule.compute(1000)", "explanation": "Polymorphically computes each rule without checking `instanceof`."},
        ],
        "example_output": "Total Tax: $230.0",
        "real_world_app": "OOPsVerse's compiler service uses this exact Strategy pattern across `piston_compatible`, `judge0`, and `wandbox` providers.",
        "practice": {
            "beginner": "Create a `List<Runnable>` holding 3 different lambdas/tasks and execute all in a loop.",
            "intermediate": "Build a `Map<String, TaxRule>` to look up a tax strategy by string key.",
            "advanced": "Refactor a 3-branch `switch (type)` calculator into a polymorphic Strategy map.",
        },
        "starter_code": """import java.util.List;
public class Main {
    interface Task { void run(); }
    public static void main(String[] args) {
        List<Task> tasks = List.of(() -> System.out.println("T1"), () -> System.out.println("T2"));
        tasks.forEach(Task::run);
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which design pattern replaces large `if/else` chains by storing interchangeable algorithms behind a common interface?", None, None, "The Strategy pattern encapsulates interchangeable algorithms behind a common interface.", [("Singleton", False), ("Strategy", True), ("Prototype", False), ("Flyweight", False)]),
            ("true_false", "beginner", "A `List<Shape>` can hold both `Circle` and `Rectangle` instances at the same time.", None, None, "Yes, because both subtypes conform to `Shape`.", [("True", True), ("False", False)]),
            ("output_prediction", "intermediate", "In the TaxRule example, if an item uses `EssentialTax` on $200, what does `compute(200)` return?", None, "10.0", "200 * 0.05 = 10.0.", []),
            ("concept", "intermediate", "Which SOLID principle states 'software entities should be open for extension, closed for modification'?", None, "Open/Closed||KEYWORDS:open", "The Open/Closed Principle (OCP).", []),
            ("code_correction", "advanced", "Why is `List<Shape> list = new ArrayList<>();` preferred over `ArrayList<Shape> list = new ArrayList<>();` for variable/parameter types?", None, "KEYWORDS:interface||KEYWORDS:flexib", "Coding to the `List` interface lets you switch to `LinkedList` or unmodifiable lists without changing callers.", []),
        ],
    },
    {
        "number": 36,
        "module_number": 5,
        "unit_title": "Unit 5.1: Encapsulation & Data Protection",
        "slug": "encapsulation-private-fields-getters-setters",
        "title": "Encapsulation: Data Hiding with `private` Fields and Getters/Setters",
        "estimated_minutes": 15,
        "story_text": "Imagine an ATM machine with its cash vault wide open on the street—anyone could grab money or write `-5000` into the ledger! Instead, the vault is locked inside steel (`private`), and the keypad (`public deposit/withdraw`) enforces PINs, balance checks, and daily limits on every transaction.",
        "intro_text": "Encapsulation is the practice of bundling fields and methods together while hiding internal state (`private`) behind validated public methods so invariants can never be broken.",
        "explanation": _exp(
            "Encapsulation restricts direct access to an object's fields (`private`) and exposes controlled read/write behavior through public methods (getters, setters, or domain operations).",
            "To protect data integrity, enforce validation rules, and allow internal representation changes without breaking callers.",
            "Public fields allow external code to set `student.marks = -50` or `account.balance = 999999` with zero checks.",
            "Declare fields `private`. Provide getters only where reading is appropriate, and setters (or better yet, domain methods like `deposit()`) that validate inputs before mutating state.",
            ["`private` fields", "Controlled getters", "Validated setters / domain methods", "Class invariants"],
            "public class BankAccount {\n    private double balance;\n    public double getBalance() { return balance; }\n    public void deposit(double amt) {\n        if (amt <= 0) throw new IllegalArgumentException();\n        balance += amt;\n    }\n}",
            ["Encapsulation is NOT blindly generating getters and setters for every field—only expose what belongs in the contract.", "Validate every state change inside the owning class."],
            ["Prevents corrupt object states.", "Internal storage can change (e.g., `double` -> `BigDecimal`) without breaking callers."],
            ["Boilerplate getters/setters in traditional POJOs (simplified by Java Records for immutable values)."],
            ["Financial accounts", "User profiles & passwords", "Configuration validators"],
        ),
        "diagram_caption": "Encapsulation barrier: `private` state protected behind validated public API methods.",
        "example_code": """public class Main {
    static class GradeRecord {
        private final String studentName;
        private int marks;

        GradeRecord(String studentName, int marks) {
            this.studentName = studentName;
            setMarks(marks);
        }

        public String getStudentName() { return studentName; }
        public int getMarks() { return marks; }

        public void setMarks(int marks) {
            if (marks < 0 || marks > 100) {
                throw new IllegalArgumentException("Marks must be between 0 and 100");
            }
            this.marks = marks;
        }
    }

    public static void main(String[] args) {
        GradeRecord gr = new GradeRecord("Priya", 91);
        System.out.println(gr.getStudentName() + ": " + gr.getMarks());
        try {
            gr.setMarks(150);
        } catch (IllegalArgumentException e) {
            System.out.println("Blocked invalid update: " + e.getMessage());
        }
    }
}""",
        "example_explanation": [
            {"line": "private int marks;", "explanation": "Hides marks so callers cannot bypass validation."},
            {"line": "if (marks < 0 || marks > 100)", "explanation": "Enforces the domain invariant inside both the constructor and setter."},
        ],
        "example_output": "Priya: 91\nBlocked invalid update: Marks must be between 0 and 100",
        "real_world_app": "In OOPsVerse, quiz percentages and student marks are computed and validated strictly on the backend, never trusted from client forms.",
        "practice": {
            "beginner": "Encapsulate a `Temperature` class ensuring Kelvin never drops below `0.0`.",
            "intermediate": "Notice why `studentName` above has a getter but NO setter (read-only property).",
            "advanced": "Explain the difference between 'blind getters/setters' and true behavioral encapsulation ('Tell, Don't Ask').",
        },
        "starter_code": """public class Main {
    private int age;
    public void setAge(int age) { if (age >= 0) this.age = age; }
    public int getAge() { return age; }
    public static void main(String[] args) {
        Main m = new Main(); m.setAge(20); m.setAge(-5);
        System.out.println(m.getAge());
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which keyword hides an object's internal fields from direct external modification?", None, None, "`private` restricts field access strictly to the declaring class.", [("public", False), ("static", False), ("private", True), ("abstract", False)]),
            ("true_false", "beginner", "True encapsulation means automatically generating a public getter and setter for every single field in a class.", None, None, "Only expose what is needed, and prefer validated domain methods over blind setters.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "In the starter snippet (`m.setAge(20); m.setAge(-5);`), what does `m.getAge()` print?", None, "20", "The `if (age >= 0)` guard rejects -5, preserving 20.", []),
            ("code_correction", "intermediate", "Fix the encapsulation flaw: `public class User { public String passwordHash; }`", None, "private String passwordHash;||KEYWORDS:private", "Mark sensitive fields `private` and never expose raw hashes publicly.", []),
            ("concept", "advanced", "What does 'class invariant' mean in encapsulation?", None, "KEYWORDS:rule||KEYWORDS:valid||KEYWORDS:always", "A condition about an object's state that must always remain true throughout its lifetime (e.g., balance >= 0).", []),
        ],
    },
    {
        "number": 37,
        "module_number": 5,
        "unit_title": "Unit 5.1: Encapsulation & Data Protection",
        "slug": "validation-immutability-defensive-copying",
        "title": "Validation, Immutability, and Defensive Copying in Java",
        "estimated_minutes": 16,
        "story_text": "Suppose you hand someone a locked photo album, but you accidentally keep a spare key inside a shared `List` they handed you earlier. If they modify their original `List`, your 'immutable' album silently changes! Defensive copying makes a fresh private copy at the door so outside mutations can never sneak in.",
        "intro_text": "Simply marking a field `private final` is NOT enough for immutability if that field holds a mutable object like `Date`, an array, or `ArrayList`. Defensive copying completes the fortress.",
        "explanation": _exp(
            "An immutable class's state cannot change after construction. Defensive copying creates private clones of mutable inputs on construction and unmodifiable/copied outputs on getters.",
            "To guarantee thread safety, cache safety, and tamper-proof value objects.",
            "If a caller passes a `List` to your constructor and keeps a reference, calling `callerList.clear()` mutates your object unless you copy it.",
            "Recipe for immutable classes: 1) `final class`, 2) all fields `private final`, 3) no setters, 4) validate & copy mutable inputs (`List.copyOf(items)` or `new Date(d.getTime())`), 5) return unmodifiable/copied views from getters.",
            ["`final class`", "`private final` fields", "Input defensive copy (`List.copyOf`)", "Output unmodifiable view"],
            "public final class Schedule {\n    private final List<String> slots;\n    public Schedule(List<String> slots) { this.slots = List.copyOf(slots); }\n    public List<String> getSlots() { return slots; }\n}",
            ["`List.copyOf()` creates an unmodifiable copy AND rejects nulls.", "Always copy BEFORE validating if mutability across threads is possible.", "Use `java.time.LocalDate` (immutable) instead of legacy `java.util.Date` (mutable)."],
            ["Inherently thread-safe with zero synchronization locks.", "Safe as HashMap keys and cache entries."],
            ["Allocates a new object whenever a modified version is needed."],
            ["`String`, `LocalDate`, `BigDecimal`", "Configuration snapshots", "Domain value objects (`Money`, `DateRange`)"],
        ),
        "diagram_caption": "Four-step pipeline for building tamper-proof immutable classes with defensive copying.",
        "example_code": """import java.util.ArrayList;
import java.util.List;

public class Main {
    static final class Transcript {
        private final String studentRegNo;
        private final List<String> courses;

        Transcript(String studentRegNo, List<String> courses) {
            this.studentRegNo = studentRegNo;
            this.courses = List.copyOf(courses); // Defensive immutable copy
        }

        public String getStudentRegNo() { return studentRegNo; }
        public List<String> getCourses() { return courses; }
    }

    public static void main(String[] args) {
        List<String> raw = new ArrayList<>();
        raw.add("Java OOP");
        Transcript t = new Transcript("24CS101", raw);

        raw.add("Tampered Course"); // Mutating caller's list does NOT affect Transcript!
        System.out.println(t.getStudentRegNo() + " -> " + t.getCourses());
    }
}""",
        "example_explanation": [
            {"line": "this.courses = List.copyOf(courses);", "explanation": "Copies elements into a brand-new unmodifiable list so caller edits cannot leak in."},
            {"line": "raw.add(\"Tampered Course\");", "explanation": "Proves the Transcript remains completely immune to external list mutation."},
        ],
        "example_output": "24CS101 -> [Java OOP]",
        "real_world_app": "Modern Java APIs use `List.copyOf()` and `Map.copyOf()` extensively to guarantee immutable security contexts.",
        "practice": {
            "beginner": "List the 5 steps to make a Java class truly immutable.",
            "intermediate": "Replace `List.copyOf(courses)` with `this.courses = courses;` in the compiler and observe the security leak!",
            "advanced": "Explain why `t.getCourses().add(\"Hack\")` throws `UnsupportedOperationException` with `List.copyOf`.",
        },
        "starter_code": """import java.util.*;
public class Main {
    public static void main(String[] args) {
        List<String> orig = new ArrayList<>(List.of("OOP"));
        List<String> safe = List.copyOf(orig);
        orig.add("Extra");
        System.out.println(safe);
    }
}""",
        "questions": [
            ("mcq", "beginner", "Which Java standard library method creates an unmodifiable defensive copy of a `List`?", None, None, "`List.copyOf(list)` creates an independent unmodifiable list.", [("Collections.sort()", False), ("List.copyOf()", True), ("Arrays.asList()", False), ("list.clone()", False)]),
            ("true_false", "beginner", "Marking a field `private final List<String> items` automatically prevents callers from mutating the list if they still hold the original reference.", None, None, "Without defensive copying, external holders of the same list reference can still call `.add()` or `.clear()`.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What happens when someone calls `List.of(\"A\").add(\"B\")`?", None, "UnsupportedOperationException||KEYWORDS:unsupportedoperationexception", "Unmodifiable lists throw `UnsupportedOperationException` on structural modification.", []),
            ("code_correction", "intermediate", "Fix the mutability leak in `Team(List<String> m) { this.members = m; }`.", None, "List.copyOf(m)||KEYWORDS:copyOf||KEYWORDS:new ArrayList", "Use `this.members = List.copyOf(m);` (or `Collections.unmodifiableList(new ArrayList<>(m))`).", []),
            ("concept", "advanced", "Why are immutable objects automatically thread-safe?", None, "KEYWORDS:state||KEYWORDS:change||KEYWORDS:shared", "Because their state can never be modified after construction, eliminating race conditions on reads.", []),
        ],
    },
    {
        "number": 38,
        "module_number": 5,
        "unit_title": "Unit 5.1: Encapsulation & Data Protection",
        "slug": "java-records-immutable-data-carriers",
        "title": "Java Records for Concise Immutable Data Carriers",
        "estimated_minutes": 14,
        "story_text": "Writing a traditional Java class just to carry an `(x, y)` coordinate or a `(regNo, score)` DTO used to require 40 lines of `private final` fields, constructors, getters, `equals`, `hashCode`, and `toString`. Java 16+ `record` types condense all 40 lines into a single crystal-clear declaration.",
        "intro_text": "Java `record` classes are special immutable data carriers where the compiler automatically generates `private final` fields, canonical constructor, accessor methods, `equals()`, `hashCode()`, and `toString()`.",
        "explanation": _exp(
            "A `record` is a restricted, implicitly `final` class designed specifically to model immutable data aggregates concisely.",
            "To eliminate repetitive POJO boilerplate while enforcing clean immutability.",
            "Long boilerplate classes hide bugs in hand-written `equals`/`hashCode` methods.",
            "Declare `record StudentScore(String regNo, int marks) {}`. You can add a 'compact constructor' to validate inputs without repeating `this.x = x` assignments.",
            ["Record header (components)", "Auto-generated accessors (`regNo()`, not `getRegNo()`)", "Compact constructor for validation", "Implicitly `final`"],
            "public record Point(int x, int y) {\n    public Point { if (x < 0 || y < 0) throw new IllegalArgumentException(); }\n}",
            ["Records are implicitly `final` and extend `java.lang.Record` (cannot extend another class).", "Records CAN implement interfaces.", "Accessor names match component names (`p.x()`, not `p.getX()`)."],
            ["Dramatically cleaner, safer DTOs and value objects.", "Zero `equals`/`hashCode` drift bugs."],
            ["Cannot have mutable instance fields or extend abstract classes."],
            ["API Request/Response DTOs", "Coordinate / Money value types", "Composite Map keys"],
        ),
        "diagram_caption": "Comparing a 30+ line immutable POJO against a concise 1-line Java Record.",
        "example_code": """public class Main {
    public record QuizSummary(String topicTitle, int score, int maxScore) {
        public QuizSummary {
            if (maxScore <= 0 || score < 0 || score > maxScore) {
                throw new IllegalArgumentException("Invalid quiz score range");
            }
        }

        public double percentage() {
            return (score * 100.0) / maxScore;
        }
    }

    public static void main(String[] args) {
        QuizSummary q1 = new QuizSummary("Inheritance", 9, 10);
        QuizSummary q2 = new QuizSummary("Inheritance", 9, 10);
        System.out.println(q1);
        System.out.println("Topic: " + q1.topicTitle() + " (" + q1.percentage() + "%)");
        System.out.println("Value equals? " + q1.equals(q2));
    }
}""",
        "example_explanation": [
            {"line": "public QuizSummary { ... }", "explanation": "Compact constructor validates invariants; compiler assigns fields automatically afterward."},
            {"line": "q1.equals(q2)", "explanation": "Returns true automatically based on component values."},
        ],
        "example_output": "QuizSummary[topicTitle=Inheritance, score=9, maxScore=10]\nTopic: Inheritance (90.0%)\nValue equals? true",
        "real_world_app": "Spring Boot 3 and modern Java APIs use `record` types for DTOs, configuration properties, and event payloads.",
        "practice": {
            "beginner": "Create a `record Book(String isbn, String title)` and print two equal instances.",
            "intermediate": "Add a compact constructor validating `title` is non-blank in `Book`.",
            "advanced": "Explain why a `record` cannot extend an `abstract class`, yet CAN implement an `interface`.",
        },
        "starter_code": """public class Main {
    record User(int id, String name) {}
    public static void main(String[] args) {
        User u = new User(1, "Aarav");
        System.out.println(u.name() + " -> " + u);
    }
}""",
        "questions": [
            ("mcq", "beginner", "Given `record Student(String regNo, String name) {}`, how do you read the name of `s`?", None, None, "Record accessors use the component name directly: `s.name()`.", [("s.getName()", False), ("s.name()", True), ("s.name", False), ("Student.name(s)", False)]),
            ("true_false", "beginner", "A Java `record` can extend an abstract class using `extends`.", None, None, "Records implicitly extend `java.lang.Record` and cannot extend any other class (though they can implement interfaces).", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "What does `new Point(3, 4).equals(new Point(3, 4))` return for `record Point(int x, int y) {}`?", None, "true", "Records auto-generate value-based `equals()` and `hashCode()`.", []),
            ("code_correction", "intermediate", "Why does `record Box(int w) { int h; }` fail to compile?", None, "KEYWORDS:instance field||KEYWORDS:component", "Records cannot declare extra non-static instance fields outside the record header.", []),
            ("concept", "advanced", "What is a 'compact constructor' in a Java record used for?", None, "KEYWORDS:validat||KEYWORDS:normaliz", "Validating or normalizing component parameters without repeating field assignments.", []),
        ],
    },
    {
        "number": 39,
        "module_number": 5,
        "unit_title": "Unit 5.2: Abstraction via Abstract Classes & Interfaces",
        "slug": "abstraction-principles-what-vs-how",
        "title": "Abstraction Principles: Separating What from How",
        "estimated_minutes": 14,
        "story_text": "When you press the brake pedal in a car, you care about ONE thing: the car slows down safely (WHAT). You don't need to know whether it uses hydraulic disc pads or regenerative EV braking under the hood (HOW). Abstraction exposes the clean pedal and hides the mechanical complexity.",
        "intro_text": "Abstraction is the fourth pillar of OOP. It lowers cognitive load and decouples software layers by exposing essential operations while hiding implementation details.",
        "explanation": _exp(
            "Abstraction focuses on exposing WHAT an object does (its public contract) while hiding HOW those operations are internally implemented.",
            "To reduce complexity, isolate breaking changes, and enable swappable implementations.",
            "If UI code knows SQL table names or payment gateway HTTP headers directly, every infrastructure change breaks the UI.",
            "Java achieves abstraction at two levels: partial-to-full via `abstract` classes, and pure capability contracts via `interface` types.",
            ["Contract (WHAT)", "Implementation (HOW)", "Information hiding", "Dependency Inversion"],
            "interface StorageService { void save(String path, byte[] data); }\n// Callers depend on StorageService, unaware if it's Local or Supabase!",
            ["Expose minimal, cohesive abstractions.", "Never leak internal implementation types (like SQL ResultSet) in high-level interfaces."],
            ["Swap backends (local storage <-> Supabase, H2 <-> Postgres) cleanly.", "Much easier testing with fake/mock implementations."],
            ["Premature over-abstraction for trivial one-off classes adds unnecessary files."],
            ["JDBC (`Connection`, `Statement`)", "Java Collections (`List`, `Map`)", "Cloud storage & compiler adapters"],
        ),
        "diagram_caption": "Abstraction boundary separating caller's clean WHAT contract from hidden HOW internals.",
        "example_code": """public class Main {
    interface Compressor {
        String compress(String data);
    }

    static class SimpleRunLength implements Compressor {
        @Override
        public String compress(String data) {
            return "[Compressed:" + data.length() + "chars]";
        }
    }

    static void uploadBackup(Compressor c, String payload) {
        System.out.println("Uploading -> " + c.compress(payload));
    }

    public static void main(String[] args) {
        uploadBackup(new SimpleRunLength(), "OOPsVerse-DB-Snapshot");
    }
}""",
        "example_explanation": [
            {"line": "static void uploadBackup(Compressor c, ...)", "explanation": "Depends only on WHAT `Compressor` can do, completely decoupled from HOW it compresses."},
        ],
        "example_output": "Uploading -> [Compressed:21chars]",
        "real_world_app": "OOPsVerse's `storage_service` abstracts `local` vs `supabase` behind `save_private_object` and `read_private_object`.",
        "practice": {
            "beginner": "Explain the difference between Encapsulation and Abstraction in two sentences.",
            "intermediate": "Swap `SimpleRunLength` with a `NoOpCompressor` without editing `uploadBackup`.",
            "advanced": "Explain why leaking a vendor-specific class in an interface breaks abstraction.",
        },
        "starter_code": """public class Main {
    interface Switchable { void turnOn(); }
    static class Lamp implements Switchable {
        public void turnOn() { System.out.println("Lamp glowing"); }
    }
    public static void main(String[] args) {
        Switchable s = new Lamp(); s.turnOn();
    }
}""",
        "questions": [
            ("mcq", "beginner", "What is the primary goal of Abstraction in OOP?", None, None, "Separating WHAT an object does from HOW it does it internally.", [("Making all fields public", False), ("Exposing essential behavior while hiding implementation details", True), ("Removing all methods", False), ("Avoiding interfaces", False)]),
            ("true_false", "beginner", "Abstraction and Encapsulation are identical concepts with no distinction.", None, None, "Encapsulation hides/protects internal state; Abstraction hides implementation complexity behind contracts.", [("True", False), ("False", True)]),
            ("concept", "intermediate", "Which Java mechanisms implement abstraction?", None, "KEYWORDS:abstract,interface", "Abstract classes and Interfaces.", []),
            ("output_prediction", "intermediate", "If `uploadBackup(Compressor c)` takes the `Compressor` interface, do you need to edit `uploadBackup` when adding `GzipCompressor`?", None, "No||KEYWORDS:no", "No! It works automatically with any new `Compressor` implementation.", []),
            ("code_correction", "advanced", "Why does returning `ArrayList` instead of `List` from an API method weaken abstraction?", None, "KEYWORDS:implementation||KEYWORDS:interface", "It ties callers to a concrete implementation rather than the `List` contract.", []),
        ],
    },
    {
        "number": 40,
        "module_number": 5,
        "unit_title": "Unit 5.2: Abstraction via Abstract Classes & Interfaces",
        "slug": "abstract-classes-and-abstract-methods",
        "title": "Abstract Classes and Abstract Methods",
        "estimated_minutes": 15,
        "story_text": "Think of a 'ReportTemplate' at a university: every report prints the university header and timestamp the exact same way (concrete method), while the middle data section MUST be filled in differently by each department (abstract method). Nobody can print a blank template directly—only complete department reports can be generated.",
        "intro_text": "An `abstract` class bridges concrete classes and interfaces: it can declare shared fields, constructors, and implemented methods alongside `abstract` methods that subclasses must implement.",
        "explanation": _exp(
            "An `abstract class` cannot be instantiated directly with `new`. It may contain both `abstract` methods (no body) and regular concrete methods, fields, and constructors.",
            "To share common state and partial implementation across tightly related IS-A subclasses while enforcing required overrides.",
            "When subclasses share instance state and helper logic, a pure interface cannot hold mutable instance fields or constructors.",
            "Subclasses extend the abstract class and must implement every inherited abstract method—otherwise the subclass itself must also be declared `abstract`.",
            ["`abstract class`", "`abstract` method (ends with `;`, no `{}`)", "Shared constructors & fields", "Concrete template methods"],
            "abstract class Report {\n    protected String title;\n    Report(String title) { this.title = title; }\n    abstract void writeBody();\n}",
            ["You CANNOT write `new AbstractClass()` directly.", "An abstract class can have 0 abstract methods (still prevents direct instantiation).", "A class with at least one `abstract` method MUST be declared `abstract`."],
            ["Combines code reuse (shared fields/methods) with forced subclass contracts."],
            ["A subclass can extend only ONE abstract class."],
            ["Template Method frameworks", "GUI base widgets", "Java `AbstractList` / `AbstractMap`"],
        ),
        "diagram_caption": "UML diagram of `abstract class ReportExporter` implemented by `PdfExporter`.",
        "example_code": """public class Main {
    static abstract class ReportExporter {
        protected final String title;
        ReportExporter(String title) { this.title = title; }

        public final void generate() {
            System.out.println("=== " + title + " ===");
            writeBody();
            System.out.println("=== End of Report ===");
        }

        protected abstract void writeBody();
    }

    static class CsvExporter extends ReportExporter {
        CsvExporter(String title) { super(title); }
        @Override
        protected void writeBody() {
            System.out.println("regNo,score\\n24CS101,95");
        }
    }

    public static void main(String[] args) {
        ReportExporter exp = new CsvExporter("Java OOP Marks");
        exp.generate();
    }
}""",
        "example_explanation": [
            {"line": "protected abstract void writeBody();", "explanation": "Forces every concrete exporter subclass to define its own format body."},
            {"line": "ReportExporter(String title)", "explanation": "Abstract classes CAN have constructors invoked via `super(title)` from subclasses."},
        ],
        "example_output": "=== Java OOP Marks ===\nregNo,score\n24CS101,95\n=== End of Report ===",
        "real_world_app": "Java's `java.io.InputStream` is an abstract class where subclasses only need to implement `abstract int read()`.",
        "practice": {
            "beginner": "Try `new ReportExporter(\"Test\")` in the compiler and note the exact compile error.",
            "intermediate": "Add an `ExcelExporter extends ReportExporter` implementing `writeBody()`.",
            "advanced": "Explain why an `abstract class` IS allowed to have a constructor even though it cannot be instantiated directly.",
        },
        "starter_code": """public class Main {
    static abstract class Shape { abstract double area(); }
    static class Square extends Shape {
        double s; Square(double s){ this.s = s; }
        @Override double area() { return s * s; }
    }
    public static void main(String[] args) { System.out.println(new Square(5).area()); }
}""",
        "questions": [
            ("mcq", "beginner", "Can an `abstract class` have a constructor in Java?", None, None, "Yes! Its constructor initializes shared fields when invoked via `super(...)` by concrete subclasses.", [("No, never", False), ("Yes, invoked by subclasses via super()", True), ("Only static constructors", False), ("Only if it has no fields", False)]),
            ("true_false", "beginner", "You can instantiate an abstract class directly using `new MyAbstractClass()`.", None, None, "Abstract classes cannot be instantiated directly.", [("True", False), ("False", True)]),
            ("output_prediction", "intermediate", "If `class B extends A` and `A` has `abstract void run()`, what happens if `B` does NOT implement `run()` and isn't marked `abstract`?", None, "Compile error||KEYWORDS:compile", "Compilation fails because concrete subclass B must implement all inherited abstract methods.", []),
            ("code_correction", "intermediate", "Fix the syntax error: `abstract class Car { abstract void drive() {} }`", None, "abstract void drive();||KEYWORDS:drive();", "Abstract methods cannot have a `{}` body; end with `;`.", []),
            ("concept", "advanced", "Can an `abstract` method also be marked `private` or `static`?", None, "No||KEYWORDS:no", "No—both `private` and `static` prevent overriding, contradicting `abstract`.", []),
        ],
    },
    {
        "number": 41,
        "module_number": 5,
        "unit_title": "Unit 5.2: Abstraction via Abstract Classes & Interfaces",
        "slug": "interfaces-constants-multiple-implementation",
        "title": "Interfaces, Constants, and Multiple Interface Implementation",
        "estimated_minutes": 16,
        "story_text": "A USB-C port is an interface contract: laptops, phones, power banks, and monitors are completely unrelated devices, yet any device implementing the USB-C spec plugs in effortlessly. Even better, a smartphone can support USB-C, Wi-Fi, and Bluetooth at the exact same time!",
        "intro_text": "An `interface` defines a pure capability contract (CAN-DO) that unrelated classes can adopt via `implements`. Because a class can implement any number of interfaces, interfaces unlock multiple-type polymorphism safely.",
        "explanation": _exp(
            "An `interface` is a reference type defining abstract method contracts (plus constants and optional default/static/private methods). Classes adopt it with `implements`.",
            "To define decoupled capability contracts across unrelated class hierarchies.",
            "Unrelated classes like `Invoice`, `Student`, and `Image` might all need to be `Exportable` without sharing a common parent class.",
            "Interface fields are implicitly `public static final` constants. Traditional interface methods are implicitly `public abstract`. Implementing classes must declare overridden interface methods `public`.",
            ["`interface` & `implements`", "Implicit `public static final` constants", "Multiple `implements A, B, C`", "Functional interfaces (1 abstract method -> Lambdas!)"],
            "interface Exportable { void export(); }\ninterface Auditable { String auditTag(); }\nclass Report implements Exportable, Auditable { ... }",
            ["Every method implemented from an interface MUST be `public`.", "Interfaces CANNOT have instance fields (state) or constructors.", "A functional interface has exactly one abstract method (`@FunctionalInterface`)."],
            ["Supports multiple capabilities cleanly.", "Enables lambda expressions and clean mocking."],
            ["Cannot hold mutable per-instance state."],
            ["`Comparable`, `Runnable`, `AutoCloseable`", "Dependency Injection service contracts", "Lambda callbacks"],
        ),
        "diagram_caption": "SmartPhone implementing three orthogonal capability interfaces simultaneously.",
        "example_code": """public class Main {
    interface Camera { void snap(); }
    interface Gps { String coordinates(); }

    static class Drone implements Camera, Gps {
        @Override
        public void snap() { System.out.println("Aerial photo captured!"); }
        @Override
        public String coordinates() { return "12.97N, 77.59E"; }
    }

    public static void main(String[] args) {
        Drone d = new Drone();
        d.snap();
        System.out.println("Location: " + d.coordinates());
    }
}""",
        "example_explanation": [
            {"line": "class Drone implements Camera, Gps", "explanation": "Adopts two independent capability contracts in one class."},
            {"line": "public void snap()", "explanation": "Must be `public` because interface methods are implicitly `public`."},
        ],
        "example_output": "Aerial photo captured!\nLocation: 12.97N, 77.59E",
        "real_world_app": "Java's `Comparable<T>` interface lets `Collections.sort()` sort Students, Dates, or Products uniformly.",
        "practice": {
            "beginner": "Implement `Comparable<Student>` or a custom `Printable` interface on two unrelated classes.",
            "intermediate": "Create an interface `Discountable` and implement it with a Java lambda expression.",
            "advanced": "Explain why interface fields are automatically `public static final`.",
        },
        "starter_code": """public class Main {
    interface Greeter { void greet(String name); }
    public static void main(String[] args) {
        Greeter g = name -> System.out.println("Welcome, " + name);
        g.greet("Student");
    }
}""",
        "questions": [
            ("mcq", "beginner", "What modifiers are implicitly applied to any variable declared inside a Java `interface`?", None, None, "All fields in an interface are implicitly `public static final` constants.", [("private", False), ("public static final", True), ("protected", False), ("transient", False)]),
            ("true_false", "beginner", "An interface can declare constructors to initialize instance fields.", None, None, "Interfaces have neither instance fields nor constructors.", [("True", False), ("False", True)]),
            ("code_correction", "intermediate", "Fix the visibility error when implementing `interface A { void go(); }`: `class B implements A { void go() {} }`", None, "public void go()||KEYWORDS:public void go", "Interface methods are implicitly `public`, so `B.go()` must be marked `public`.", []),
            ("output_prediction", "intermediate", "How many abstract methods does a `@FunctionalInterface` (like `Runnable`) have?", None, "1||KEYWORDS:1,one", "Exactly one abstract method, allowing lambda expressions.", []),
            ("concept", "advanced", "Which keyword does one interface use to inherit from another interface (`interface B ___ A`)?", None, "extends||KEYWORDS:extends", "Interfaces extend other interfaces using `extends` (even multiple: `interface C extends A, B`).", []),
        ],
    },
    {
        "number": 42,
        "module_number": 5,
        "unit_title": "Unit 5.2: Abstraction via Abstract Classes & Interfaces",
        "slug": "default-static-private-methods-in-interfaces",
        "title": "`default`, `static`, and `private` Methods in Interfaces",
        "estimated_minutes": 15,
        "story_text": "When Java 8 introduced Streams, Oracle needed to add `.stream()` to the `Collection` interface. If they had added a plain abstract method, millions of existing third-party collection classes worldwide would have broken overnight! Adding `default` methods let `Collection` evolve smoothly without breaking existing implementations.",
        "intro_text": "Modern Java interfaces (Java 8 & Java 9+) are far richer than pure abstract lists: `default` methods support backward-compatible evolution, `static` methods provide helpers, and `private` methods share internal logic cleanly.",
        "explanation": _exp(
            "Java 8 added `default` (overridable instance behavior) and `static` (interface-scoped helpers) methods to interfaces; Java 9 added `private` helper methods to avoid code duplication inside interfaces.",
            "To evolve interfaces safely without breaking existing classes and keep utility helpers cohesive.",
            "Without `default` methods, adding a new method to a widely used interface breaks every existing implementer.",
            "`default` methods are inherited by implementing classes (and can be overridden). `static` interface methods are called ONLY via `InterfaceName.helper()`, NOT inherited by implementing classes. `private` methods can only be called by other methods inside that same interface.",
            ["`default` methods (Java 8)", "`static` methods (Java 8)", "`private` / `private static` helpers (Java 9)"],
            "interface Logger {\n    void write(String msg);\n    default void warn(String msg) { write(format(\"WARN\", msg)); }\n    static boolean nonEmpty(String s) { return s != null && !s.isBlank(); }\n    private String format(String lvl, String m) { return \"[\" + lvl + \"] \" + m; }\n}",
            ["`static` interface methods are NOT inherited by implementing classes—call `Logger.nonEmpty(...)`.", "Use `private` interface methods to share logic between multiple `default` methods without exposing internals.", "If two implemented interfaces have conflicting `default` methods, the class must override and resolve them."],
            ["Backward-compatible interface evolution.", "Cleaner, self-contained helper logic inside interfaces."],
            ["Interfaces still cannot hold mutable instance state."],
            ["`java.util.Collection.stream()`", "`Comparator.thenComparing()`", "Fluent validation interfaces"],
        ),
        "diagram_caption": "All four method varieties permitted inside modern Java 9+ interfaces.",
        "example_code": """public class Main {
    interface AuditLogger {
        void logRaw(String line);

        default void info(String msg) {
            logRaw(format("INFO", msg));
        }

        default void warn(String msg) {
            logRaw(format("WARN", msg));
        }

        static boolean isValidMessage(String msg) {
            return msg != null && !msg.isBlank();
        }

        private String format(String level, String msg) {
            return "[" + level + "] " + msg;
        }
    }

    static class ConsoleLogger implements AuditLogger {
        @Override
        public void logRaw(String line) { System.out.println(line); }
    }

    public static void main(String[] args) {
        if (AuditLogger.isValidMessage("System ready")) {
            AuditLogger logger = new ConsoleLogger();
            logger.info("System ready");
            logger.warn("Low disk threshold");
        }
    }
}""",
        "example_explanation": [
            {"line": "private String format(...)", "explanation": "Java 9+ private helper shared cleanly by `info()` and `warn()`."},
            {"line": "AuditLogger.isValidMessage(...)", "explanation": "Static interface method invoked directly on the interface name."},
        ],
        "example_output": "[INFO] System ready\n[WARN] Low disk threshold",
        "real_world_app": "Java's `Comparator` uses `default` (`reversed()`, `thenComparing()`) and `static` (`comparing()`) methods extensively.",
        "practice": {
            "beginner": "Add a `default void error(String msg)` method to `AuditLogger` reusing `format`.",
            "intermediate": "Verify that calling `logger.isValidMessage(...)` on a `ConsoleLogger` instance fails to compile (static interface methods aren't inherited).",
            "advanced": "Explain why Java 9 introduced `private` methods in interfaces.",
        },
        "starter_code": """public class Main {
    interface Helper {
        default void sayHi() { System.out.println(prefix() + "Hi"); }
        private String prefix() { return ">> "; }
    }
    static class Impl implements Helper {}
    public static void main(String[] args) { new Impl().sayHi(); }
}""",
        "questions": [
            ("mcq", "beginner", "Why were `default` methods introduced in Java 8 interfaces?", None, None, "To allow adding new methods to interfaces without breaking existing implementing classes.", [("To replace classes completely", False), ("For backward-compatible interface evolution", True), ("To allow private fields in interfaces", False), ("To disable lambdas", False)]),
            ("true_false", "beginner", "A `static` method defined in an interface is inherited by implementing classes and can be called via `implementingObj.staticMethod()`.", None, None, "Static interface methods are NOT inherited; call them via `InterfaceName.method()`.", [("True", False), ("False", True)]),
            ("mcq", "intermediate", "Which Java version introduced `private` helper methods inside interfaces?", None, None, "Private interface methods were added in Java 9.", [("Java 7", False), ("Java 8", False), ("Java 9", True), ("Java 21", False)]),
            ("code_correction", "intermediate", "Fix the call to a static method `isValid()` defined on `interface Validator`: `new MyValidator().isValid()`", None, "Validator.isValid()||KEYWORDS:Validator.isValid", "Call static interface methods directly on the interface name: `Validator.isValid()`.", []),
            ("concept", "advanced", "What problem do `private` methods inside interfaces solve?", None, "KEYWORDS:duplicat||KEYWORDS:default", "They let multiple `default` or `static` methods inside the interface share internal helper code without exposing it as part of the public API.", []),
        ],
    },
    {
        "number": 43,
        "module_number": 5,
        "unit_title": "Unit 5.2: Abstraction via Abstract Classes & Interfaces",
        "slug": "abstract-classes-vs-interfaces-design-choice",
        "title": "Abstract Classes vs. Interfaces & Choosing the Right Abstraction",
        "estimated_minutes": 16,
        "story_text": "Choosing between an abstract class and an interface is like choosing between a shared family franchise manual and an industry safety certification. A franchise manual shares recipes, staff uniforms, and store state (Abstract Class). A safety certification applies across restaurants, hospitals, and factories alike (Interface).",
        "intro_text": "Even with Java 8+ `default` methods, abstract classes and interfaces serve distinct architectural roles. In this capstone lesson, you'll synthesize all five modules to choose the right abstraction every time.",
        "explanation": _exp(
            "Abstract classes share identity, mutable state, constructors, and protected helpers across IS-A subtypes. Interfaces define pure capability contracts across unrelated types and allow multiple implementation.",
            "To make intentional, maintainable architectural choices across real Java projects.",
            "Picking an abstract class when an interface fits locks subclasses out of extending any other base class.",
            "Rule of thumb: Start with an `interface` for behavioral contracts and dependency injection; use an `abstract class` only when closely related classes genuinely share state, constructors, or template skeletons.",
            ["State & Constructors (Abstract Class only)", "Multiple Inheritance (Interface only)", "IS-A Taxonomy vs CAN-DO Capability", "Combined pattern: `interface` + `abstract` skeletal implementation (`List` + `AbstractList`)"],
            "interface Repository<T> { T findById(int id); }\nabstract class BaseJdbcRepo<T> implements Repository<T> {\n    protected final DataSource ds; // shared state!\n}",
            ["Prefer interfaces for public APIs and service boundaries.", "Combine both: define an `interface` for the contract and an optional `abstract` base class for shared helper state (`List` + `AbstractList`).", "Keep hierarchies shallow and favor composition."],
            ["Maximum flexibility across teams.", "Crystal-clear separation between contract and shared skeletal code."],
            ["Mixing business state into interfaces isn't possible (by design)."],
            ["JDK Collections (`List` + `AbstractList`)", "Service/Storage layers", "Enterprise plugin ecosystems"],
        ),
        "diagram_caption": "Decision guide contrasting when to choose an Abstract Class vs an Interface.",
        "example_code": """public class Main {
    // Contract (Interface)
    interface Notifier {
        void notifyUser(String recipient, String message);
    }

    // Shared skeletal state & helper (Abstract Class)
    static abstract class BaseNotifier implements Notifier {
        protected final String appPrefix;
        BaseNotifier(String appPrefix) { this.appPrefix = appPrefix; }

        protected String format(String msg) {
            return "[" + appPrefix + "] " + msg;
        }
    }

    static class EmailNotifier extends BaseNotifier {
        EmailNotifier() { super("OOPsVerse"); }
        @Override
        public void notifyUser(String recipient, String message) {
            System.out.println("Email to " + recipient + ": " + format(message));
        }
    }

    public static void main(String[] args) {
        Notifier n = new EmailNotifier(); // Program to the Interface!
        n.notifyUser("student@oopsverse.edu", "Congratulations on completing all 43 topics!");
    }
}""",
        "example_explanation": [
            {"line": "interface Notifier", "explanation": "Clean public contract callers depend on."},
            {"line": "static abstract class BaseNotifier implements Notifier", "explanation": "Provides optional shared state (`appPrefix`) and helper (`format`) for related notifiers."},
            {"line": "Notifier n = new EmailNotifier();", "explanation": "Callers depend only on the `Notifier` interface."},
        ],
        "example_output": "Email to student@oopsverse.edu: [OOPsVerse] Congratulations on completing all 43 topics!",
        "real_world_app": "The JDK itself pairs interfaces (`List`, `Set`, `Map`) with skeletal abstract classes (`AbstractList`, `AbstractSet`, `AbstractMap`).",
        "practice": {
            "beginner": "List 3 differences between an abstract class and an interface in modern Java.",
            "intermediate": "Add an `SmsNotifier extends BaseNotifier` and also implement a `Retryable` interface on it.",
            "advanced": "Design the abstraction hierarchy (interface + optional skeletal abstract class) for a multi-provider cloud storage library.",
        },
        "starter_code": """public class Main {
    interface Service { void run(); }
    static abstract class BaseService implements Service {
        protected final String name;
        BaseService(String name) { this.name = name; }
    }
    static class AuthService extends BaseService {
        AuthService() { super("Auth"); }
        public void run() { System.out.println(name + " service running"); }
    }
    public static void main(String[] args) { Service s = new AuthService(); s.run(); }
}""",
        "questions": [
            ("mcq", "beginner", "Which construct allows a Java class to adopt multiple unrelated capabilities simultaneously?", None, None, "A class can implement multiple interfaces (`implements A, B`), whereas it can extend only one abstract class.", [("Abstract class", False), ("Interface", True), ("Final class", False), ("Record", False)]),
            ("true_false", "beginner", "An abstract class can store mutable non-final instance fields and define constructors, whereas an interface cannot.", None, None, "Interfaces only allow `public static final` constants and no constructors.", [("True", True), ("False", False)]),
            ("mcq", "intermediate", "Which JDK pair demonstrates combining an interface contract with an abstract skeletal base class?", None, None, "`List` (interface) paired with `AbstractList` (skeletal abstract class).", [("String & StringBuilder", False), ("List & AbstractList", True), ("Object & System", False), ("Math & Integer", False)]),
            ("concept", "intermediate", "When should you choose an abstract class over an interface?", None, "KEYWORDS:state||KEYWORDS:constructor||KEYWORDS:related", "When closely related IS-A classes share mutable instance state, constructors, or protected helper logic.", []),
            ("practical_coding", "advanced", "In `Service s = new AuthService();`, which principle is demonstrated by typing `s` as `Service` instead of `AuthService`?", None, "KEYWORDS:interface||KEYWORDS:abstraction||KEYWORDS:polymorphism", "Programming to an interface / abstraction (and polymorphism).", []),
        ],
    },
]
