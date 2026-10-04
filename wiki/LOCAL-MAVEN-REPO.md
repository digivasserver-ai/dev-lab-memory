# Local Maven repository + JVM toolchain

Built 2026-10-04. Everything here lives in **Termux home**, not the proot's `/root`:
the proot's `/root` is inside the container rootfs
(`…/proot-distro/containers/tumbleweed/rootfs/root`), so a container reinstall would
delete a repository that took 80 MB and several minutes to fetch.

## Layout

| path | what |
|---|---|
| `/data/data/com.termux/files/home/toolchain/` | toolchain + downloads + fetch log |
| `…/toolchain/kotlinc/` | Kotlin 2.4.20 (89.7 MB zip, sha256 verified) |
| `…/toolchain/gradle-8.14.5/` | Gradle 8.14.5 (default) |
| `…/toolchain/gradle-9.8.0/` | Gradle 9.8.0 (kept, see the KGP note) |
| `…/toolchain/apache-maven-3.10.0/` | Maven 3.10.0 (sha512 verified) |
| `…/toolchain/dl/` | original archives + published checksums + `fetch.log` |
| `…/home/m2repo/` | the local repository, 79 MB, 160 jars, 317 poms |
| `…/home/m2repo/inventory.sha256` | sha256 of every jar in the repo |

The JDK is not installed here: it is Termux's **openjdk-17 (17.0.20)** at
`/data/data/com.termux/files/usr/lib/jvm/java-17-openjdk`, reachable from the proot.
That is why the toolchain is immune to `zypper` activity.

## Using it

```sh
. /root/tc_env.sh          # JAVA_HOME, PATH, MAVEN_OPTS, GRADLE_USER_HOME
kotlinc -d classes Foo.kt
java -cp classes dev.digivas.demo.DemoKt
```

## What is proven

1. **kotlinc compiles and runs.** `kotlinc-jvm 2.4.20 (JRE 17.0.20+0)`, output:
   `kotlin-jvm local build: 1 2 Fizz 4 Buzz …` — no network, no root.
2. **Gradle resolves from the local repo with the network forbidden.**
   `gradle dependencies --configuration runtimeClasspath --offline` in `/root/ktplain`
   printed `BUILD SUCCESSFUL` and resolved `kotlin-stdlib:2.4.20` plus transitive
   `org.jetbrains:annotations:13.0` from `file://…/m2repo`.
3. **Maven runs fully offline.** `mvn -o -s settings-offline.xml validate` → `BUILD SUCCESS`.

`--offline` is the real test: it forbids network access, so a pass cannot be faked by a
cached upstream response.

## Known incompatibility: Kotlin Gradle plugin 2.4.20

`org.jetbrains.kotlin.jvm` **does not work** with either Gradle 8.14.5 or 9.8.0:

```
NoSuchMethodError: 'org.gradle.internal.buildoption.BuildOption$Value
                    org.gradle.api.internal.StartParameterInternal.getIsolatedProjects()'
  at …ProjectIsolationStartParameterAccessorG76$isProjectIsolationEnabled$2.invoke
```

**G76** names the Gradle 7.6 accessor. The plugin picks an accessor per Gradle version,
and on 8.x/9.x it selects one whose method no longer exists. This is a Kotlin-plugin ↔
Gradle incompatibility, **not** a local-repo problem: resolution succeeds and execution
then fails. Downgrading Gradle to 7.6 is the untested next step.

Workaround today: compile with `kotlinc` directly and use Gradle only for projects that do
not apply the Kotlin plugin (`/root/ktplain` shows that shape working).

## Pins

Versions are frozen in `/root/m2seed/pom.xml`, not floated: kotlin 2.4.20 (matching the
installed compiler — the 2.5.0-Beta1 tag is deliberately not used), junit 6.1.3,
surefire 3.5.2. Seeding uses `settings-seed.xml`, which mirrors central to
`repo.maven.apache.org` because **Maven's default `repo1.maven.org` is unreachable here**;
`settings-offline.xml` mirrors central to `file://…/m2repo` and sets `<offline>true</offline>`.

## Fetching more artifacts later

```sh
. /root/tc_env.sh
cd /root/m2seed
mvn -B -s settings-seed.xml dependency:get -Dartifact=<group>:<artifact>:<version>
```

Then re-generate the inventory:

```sh
cd /data/data/com.termux/files/home/m2repo
find . -name '*.jar' -not -name '*sources*' -not -name '*javadoc*' | sort | xargs sha256sum > inventory.sha256
```

## Environment notes that will bite again

- Gradle and Kotlin both ship glibc-linked native helpers (`jline-native`, `jansi`) that
  cannot load against Android's Bionic. The errors are non-fatal; both tools continue.
- `/root/fetch_toolchain.sh` and `/root/fetch_gradle.sh` resume with `curl -C -` and gate on
  checksums. **Existence is not completion** — an early version of that script skipped the
  resume because a partial file existed, then failed verification.
- XML comments cannot contain `--`; the first `settings-offline.xml` was unparseable because
  a comment contained the word "offline" written with two leading dashes.
- Long builds get killed by the environment (`signal 36`, RT signal 2). Run them detached
  with a log, and treat an empty log as "killed", never as "no output".