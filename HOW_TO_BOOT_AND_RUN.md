# How to Boot Up MySQL and Run the ACLC SMIS Java Desktop App

This guide walks you through everything from downloading the tools on the web, starting **MySQL Server** yourself, loading the database, and compiling/running the **Java Swing** desktop app manually with **`javac`/`java`** or **Apache NetBeans** (no `.bat` script needed).

> **Already installed on this PC:** OpenJDK Temurin `17.0.20.1`, MySQL Server `8.4` (Windows service `MySQL84`), and `java-desktop/lib/mysql-connector-j-8.4.0.jar`. If you are setting up on a different PC, follow **Part 1** first.

---

## Part 1: Download the Tools from the Web

| Tool | Official Download Link | Notes |
| --- | --- | --- |
| **JDK 17 or 21** (Java compiler & runtime) | [Adoptium Temurin](https://adoptium.net/) (recommended) or [Oracle JDK](https://www.oracle.com/java/technologies/downloads/) | Choose **Windows x64 `.msi`**. During install, enable **"Add to PATH"** and **"Set JAVA_HOME"**. |
| **MySQL Server 8.4** | [MySQL Community Server](https://dev.mysql.com/downloads/mysql/) | Choose **Windows (x86, 64-bit), MSI Installer**. Remember the **`root` password** you set during setup. |
| **MySQL Workbench** (GUI & ERD tool) | [MySQL Workbench](https://dev.mysql.com/downloads/workbench/) | Required by the exam rubric for ERD modeling and inspecting tables/queries. |
| **MySQL Connector/J** (JDBC driver `.jar`) | [MySQL Connector/J](https://dev.mysql.com/downloads/connector/j/) | Pick **Platform Independent**, unzip, and copy `mysql-connector-j-8.4.x.jar` into `java-desktop\lib\`. *(Already included here as `java-desktop\lib\mysql-connector-j-8.4.0.jar`.)* |
| **Apache NetBeans** (recommended IDE) | [Apache NetBeans](https://netbeans.apache.org/front/main/download/) | Download the latest installer (bundles Maven/Ant support; works smoothly with JDK 17/21 and Swing). |
| *Alternative IDEs* | [IntelliJ IDEA Community](https://www.jetbrains.com/idea/download/) or [VS Code](https://code.visualstudio.com/) (+ *Extension Pack for Java*) | Optional — use whichever IDE you are most comfortable defending in class. |

Verify Java and MySQL are ready in **PowerShell**:

```powershell
java -version
javac -version
& "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" --version
```

---

## Part 2: Boot Up MySQL Server

### Option A — PowerShell (quickest)

```powershell
# Check if MySQL84 is running
Get-Service MySQL84

# Start MySQL84 if it is Stopped
Start-Service MySQL84
```

### Option B — Windows Services GUI

1. Press `Win + R`, type `services.msc`, and press **Enter**.
2. Scroll to **`MySQL84`**.
3. If it is not **Running**, right-click it and click **Start**.

---

## Part 3: Load the Database Schema & Seed Data

### Option A — Using MySQL Command Line (`mysql.exe`)

1. Open PowerShell and log into MySQL (it will prompt for your `root` password):

   ```powershell
   & "C:\Program Files\MySQL\MySQL Server 8.4\bin\mysql.exe" -u root -p
   ```

2. Run the schema file directly from inside the MySQL prompt:

   ```sql
   SOURCE C:/Users/yuze2/Desktop/aclc-student-portal/java-desktop/sql/aclc_smis_mysql.sql;
   ```

   *(Use forward slashes `/` in `SOURCE` paths so MySQL does not treat backslashes as escape characters.)*

3. Verify the tables and sample rows loaded:

   ```sql
   USE aclc_smis;
   SHOW TABLES;
   SELECT student_id_no, full_name, course_short, year_level FROM students;
   ```

### Option B — Using MySQL Workbench (recommended for class demo)

1. Open **MySQL Workbench**.
2. Click your **Local instance MySQL84** card and enter your `root` password.
3. Go to **File → Open SQL Script...** and select:
   `C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop\sql\aclc_smis_mysql.sql`
4. Click the **Lightning Bolt (Execute)** icon to run the whole script.
5. Right-click inside the **Schemas** sidebar → **Refresh All**. Expand **`aclc_smis` → Tables** to confirm all 7 tables appear (`students`, `grade_items`, `grades`, `requirements`, `dues_months`, `receipts`, `attendance_logs`).

### Create the ERD Diagram in MySQL Workbench

1. In MySQL Workbench, go to **Database → Reverse Engineer...**
2. Select your local connection and click **Next** → enter your `root` password.
3. Check **`aclc_smis`** and click **Next → Execute → Next → Finish**.
4. Arrange the 7 tables cleanly so all foreign-key lines are visible, then save via **File → Save Model...** for your presentation.

---

## Part 4: Configure Your Database Password (`config/db.properties`)

Database credentials are kept outside Java source code and ignored by Git (`.gitignore`).

1. Copy the template file in PowerShell:

   ```powershell
   Copy-Item "C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop\config\db.properties.example" `
             "C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop\config\db.properties"
   ```

2. Open `java-desktop\config\db.properties` in Notepad, VS Code, or NetBeans and set your actual MySQL password:

   ```properties
   db.url=jdbc:mysql://localhost:3306/aclc_smis?useSSL=false&allowPublicKeyRetrieval=true&serverTimezone=Asia/Manila
   db.user=root
   db.password=YOUR_MYSQL_PASSWORD_HERE
   ```

> **Never commit `config/db.properties` to Git.** It is already listed in `java-desktop/.gitignore`.

---

## Part 5: Compile & Run from PowerShell (`javac` / `java`)

Open PowerShell and run:

```powershell
cd C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop

# 1. Create output folder for compiled .class files
New-Item -ItemType Directory -Force -Path out | Out-Null

# 2. Collect all .java files and compile them with MySQL Connector/J on the classpath
$sources = Get-ChildItem -Path src -Recurse -Filter *.java | ForEach-Object { $_.FullName }
javac -encoding UTF-8 -d out -cp "lib\*" $sources

# 3. Launch the Swing desktop app
java -cp "out;lib\*" aclc.Main
```

If everything is set up correctly, the **ACLC College Ormoc — SMIS** window opens and connects to `jdbc:mysql://localhost:3306/aclc_smis` on a background thread without freezing the UI.

---

## Part 6: Open & Run in Apache NetBeans (or Other IDEs)

### Apache NetBeans

1. Open **Apache NetBeans**.
2. Go to **File → New Project... → Java with Ant → Java Project with Existing Sources** → click **Next**.
3. Set **Project Name** to `ACLC_SMIS_Desktop`.
4. Set **Project Folder** to `C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop` (or a sibling folder if NetBeans prefers a fresh folder name) → click **Next**.
5. Under **Source Package Folders**, click **Add Folder...** and select:
   `C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop\src`
   Click **Next → Finish**.
6. In the **Projects** panel, right-click **`ACLC_SMIS_Desktop` → Properties → Libraries**.
7. Click the **`+`** button next to **Classpath → Add JAR/Folder**, and select:
   `C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop\lib\mysql-connector-j-8.4.0.jar`
8. Click **Run** in the left menu of Project Properties and set **Main Class** to:
   `aclc.Main`
9. Set **Working Directory** to:
   `C:\Users\yuze2\Desktop\aclc-student-portal\java-desktop`
   *(Important so the app finds `config/db.properties`!)*
10. Click **OK**, then press **`F6`** (or click the green **Run Project** play button).

### IntelliJ IDEA Community (Brief)

1. **File → Open...** → select `java-desktop`.
2. Right-click `src` → **Mark Directory as → Sources Root**.
3. Right-click `lib\mysql-connector-j-8.4.0.jar` → **Add as Library...**.
4. Open `src\aclc\Main.java` and click the green **Run** arrow next to `main(...)`. Confirm the run configuration's **Working directory** is `java-desktop`.

### VS Code (Brief)

1. Open the `java-desktop` folder in VS Code with **Extension Pack for Java** installed.
2. In the **Java Projects** sidebar, under **Referenced Libraries**, click **`+`** and add `lib\mysql-connector-j-8.4.0.jar`.
3. Open `src\aclc\Main.java` and click **Run** above `main(String[] args)`.

---

## Troubleshooting

| Problem | Fix |
| --- | --- |
| `Communications link failure` | MySQL is stopped. Run `Start-Service MySQL84` (Part 2) and click **Reconnect** inside the app. |
| `Access denied for user 'root'@'localhost'` | Wrong password in `java-desktop\config\db.properties`. Double-check what you use in MySQL Workbench. |
| `Unknown database 'aclc_smis'` | You haven't executed `java-desktop\sql\aclc_smis_mysql.sql` yet (Part 3). |
| `javac is not recognized` | JDK `bin` folder isn't on `PATH`. Reinstall Temurin JDK 17/21 with **"Add to PATH"** checked, then restart PowerShell. |
| `ClassNotFoundException: com.mysql.cj.jdbc.Driver` | `lib\mysql-connector-j-8.4.0.jar` wasn't added to the classpath (`-cp "out;lib\*"` or IDE Libraries). |
| `config/db.properties not found` | Make sure you copied `db.properties.example` to `db.properties` and that your IDE **Working Directory** is `java-desktop`. |

For the full SQL explanation (3NF, JOINs, aggregates, transactions) and line-by-line Java walkthrough, see [`java-desktop/STUDY_GUIDE_AND_DEFENSE.md`](java-desktop/STUDY_GUIDE_AND_DEFENSE.md).
