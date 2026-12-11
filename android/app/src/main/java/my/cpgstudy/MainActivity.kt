package my.cpgstudy

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.OpenInNew
import androidx.compose.material.icons.filled.*
import androidx.compose.material.icons.outlined.BookmarkBorder
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.snapshots.SnapshotStateList
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.alpha
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val library = Library(applicationContext)
        setContent { CpgTheme { App(library) } }
        library.checkForUpdates { fresh ->
            android.widget.Toast.makeText(this, "Guidelines updated (${fresh.generated})", android.widget.Toast.LENGTH_LONG).show()
        }
    }
}

private val Teal = Color(0xFF006B88)

@Composable
fun CpgTheme(content: @Composable () -> Unit) {
    val scheme = if (isSystemInDarkTheme())
        darkColorScheme(primary = Color(0xFF7FD3EE), secondary = Color(0xFF9CCBDA))
    else lightColorScheme(primary = Teal, secondary = Color(0xFF3F6875))
    MaterialTheme(colorScheme = scheme, content = content)
}

// ---------- Navigation ----------

enum class Tab(val label: String, val icon: Int) {
    Guidelines("Guidelines", R.drawable.ic_tab_guidelines),
    Quiz("Quiz", R.drawable.ic_tab_quiz),
    Saved("Saved", R.drawable.ic_tab_saved),
    About("About", R.drawable.ic_tab_about),
}

sealed interface Screen {
    data class Home(val tab: Tab) : Screen
    data class SpecialtyList(val id: String) : Screen
    data class Detail(val cpgId: String) : Screen
    data class Quiz(val title: String, val items: List<QuizItem>) : Screen
}

val LocalLibrary = staticCompositionLocalOf<Library> { error("no library") }

@Composable
fun App(library: Library) {
    var tab by remember { mutableStateOf(Tab.Guidelines) }
    val stacks = remember { Tab.entries.associateWith { mutableStateListOf<Screen>(Screen.Home(it)) } }
    val stack = stacks.getValue(tab)

    BackHandler(enabled = stack.size > 1) { stack.removeAt(stack.lastIndex) }

    CompositionLocalProvider(LocalLibrary provides library) {
        Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        BoxWithConstraints(Modifier.fillMaxSize()) {
            val wide = maxWidth >= 600.dp
            if (wide) {
                Row(Modifier.fillMaxSize()) {
                    NavigationRail(Modifier.fillMaxHeight().systemBarsPadding()) {
                        Spacer(Modifier.height(12.dp))
                        Tab.entries.forEach { t ->
                            NavigationRailItem(
                                selected = t == tab, onClick = { if (t == tab) resetStack(stack) else tab = t },
                                icon = { Icon(painterResource(t.icon), null) }, label = { Text(t.label) })
                        }
                    }
                    Box(Modifier.weight(1f)) { TabContent(stack, wide = true) }
                }
            } else {
                Scaffold(
                    bottomBar = {
                        NavigationBar {
                            Tab.entries.forEach { t ->
                                NavigationBarItem(
                                    selected = t == tab, onClick = { if (t == tab) resetStack(stack) else tab = t },
                                    icon = { Icon(painterResource(t.icon), null) }, label = { Text(t.label) })
                            }
                        }
                    },
                    contentWindowInsets = WindowInsets(0),
                ) { pad ->
                    Box(Modifier.padding(pad)) { TabContent(stack, wide = false) }
                }
            }
        }
        }
    }
}

private fun resetStack(stack: SnapshotStateList<Screen>) {
    while (stack.size > 1) stack.removeAt(stack.lastIndex)
}

@Composable
fun TabContent(stack: SnapshotStateList<Screen>, wide: Boolean) {
    val top = stack.last()
    val push: (Screen) -> Unit = { s ->
        // On wide screens, replace the open detail instead of stacking details.
        if (wide && s is Screen.Detail && stack.last() is Screen.Detail) stack[stack.lastIndex] = s else stack.add(s)
    }
    val pop: () -> Unit = { if (stack.size > 1) stack.removeAt(stack.lastIndex) }

    if (wide && top is Screen.Detail && stack.size > 1) {
        val listScreen = stack[stack.lastIndex - 1]
        Row(Modifier.fillMaxSize()) {
            Box(Modifier.weight(0.42f)) { ScreenContent(listScreen, push, pop, showBack = stack.size > 2, selectedId = top.cpgId) }
            VerticalDivider()
            Box(Modifier.weight(0.58f)) { ScreenContent(top, push, pop, showBack = true) }
        }
    } else {
        ScreenContent(top, push, pop, showBack = stack.size > 1)
    }
}

@Composable
fun ScreenContent(screen: Screen, push: (Screen) -> Unit, pop: () -> Unit, showBack: Boolean, selectedId: String? = null) {
    Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) { ScreenBody(screen, push, pop, showBack, selectedId) }
}

@Composable
private fun ScreenBody(screen: Screen, push: (Screen) -> Unit, pop: () -> Unit, showBack: Boolean, selectedId: String?) {
    val lib = LocalLibrary.current
    when (screen) {
        is Screen.Home -> when (screen.tab) {
            Tab.Guidelines -> StyledHome(lib.homeStyle.value, push, selectedId) {
                push(Screen.Quiz("Quick quiz", lib.makeQuiz(QuizScope.All, 10)))
            }
            Tab.Quiz -> StyledQuizHome(push)
            Tab.Saved -> SavedScreen(push, selectedId)
            Tab.About -> AboutScreen()
        }
        is Screen.SpecialtyList -> SpecialtyScreen(screen.id, push, pop, selectedId)
        is Screen.Detail -> DetailScreen(screen.cpgId, push, pop, showBack)
        is Screen.Quiz -> key(screen) { QuizScreen(screen.title, screen.items, pop) }
    }
}

// ---------- Shared bits ----------

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun Bar(title: String, onBack: (() -> Unit)?, actions: @Composable RowScope.() -> Unit = {}) {
    TopAppBar(
        title = { Text(title, maxLines = 1, overflow = TextOverflow.Ellipsis) },
        navigationIcon = {
            if (onBack != null) IconButton(onClick = onBack) { Icon(Icons.AutoMirrored.Filled.ArrowBack, "Back") }
        },
        actions = actions,
        windowInsets = WindowInsets.statusBars,
    )
}

fun specialtyIcon(id: String): ImageVector = when (id) {
    "cardio" -> Icons.Filled.Favorite
    "endo" -> Icons.Filled.WaterDrop
    "resp" -> Icons.Filled.Air
    "infect" -> Icons.Filled.Coronavirus
    "psych" -> Icons.Filled.Psychology
    "neuro" -> Icons.Filled.Hub
    "renal" -> Icons.Filled.Science
    "rheum" -> Icons.Filled.DirectionsWalk
    "womens" -> Icons.Filled.PregnantWoman
    "paeds" -> Icons.Filled.ChildCare
    "cancer" -> Icons.Filled.HealthAndSafety
    "lifestyle" -> Icons.Filled.Eco
    "haem" -> Icons.Filled.Bloodtype
    "eye" -> Icons.Filled.Visibility
    "dental" -> Icons.Filled.MedicalServices
    else -> Icons.Filled.LocalHospital
}

@Composable
fun CpgRow(cpg: Cpg, selected: Boolean, onClick: () -> Unit) {
    ListItem(
        leadingContent = { SpecialtyBadge(cpg.specialty, 36, solid = false) },
        headlineContent = { Text(cpg.title, fontWeight = FontWeight.Medium) },
        supportingContent = {
            val bits = buildList {
                add(cpg.editionLabel)
                if (cpg.hasSummary) add("Key points")
                if (cpg.mcqs.isNotEmpty()) add("${cpg.mcqs.size} MCQs")
            }
            Text(bits.joinToString("  ·  "))
        },
        trailingContent = { Icon(Icons.Filled.ChevronRight, null) },
        colors = if (selected) ListItemDefaults.colors(containerColor = MaterialTheme.colorScheme.secondaryContainer)
        else ListItemDefaults.colors(),
        modifier = Modifier.clickable(onClick = onClick),
    )
}

// ---------- Guidelines ----------

@Composable
fun LibraryScreen(push: (Screen) -> Unit, selectedId: String?) {
    val lib = LocalLibrary.current
    var query by remember { mutableStateOf("") }
    var summarisedOnly by remember { mutableStateOf(false) }
    Column(Modifier.fillMaxSize()) {
        Bar("Malaysian CPGs", null)
        OutlinedTextField(
            value = query, onValueChange = { query = it },
            placeholder = { Text("Search titles and key points") },
            leadingIcon = { Icon(Icons.Filled.Search, null) },
            trailingIcon = { if (query.isNotEmpty()) IconButton(onClick = { query = "" }) { Icon(Icons.Filled.Close, "Clear") } },
            singleLine = true,
            shape = RoundedCornerShape(28.dp),
            modifier = Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 4.dp),
        )
        LazyColumn(Modifier.fillMaxSize()) {
            if (query.isBlank()) {
                item {
                    ListItem(
                        headlineContent = { Text("Summarised CPGs only") },
                        trailingContent = { Switch(checked = summarisedOnly, onCheckedChange = { summarisedOnly = it }) },
                    )
                }
                items(lib.specialties, key = { it.id }) { spec ->
                    val all = lib.cpgsIn(spec.id)
                    val shown = if (summarisedOnly) all.filter { it.hasSummary } else all
                    if (shown.isNotEmpty()) {
                        ListItem(
                            leadingContent = {
                                SpecialtyBadge(spec.id, 42)
                            },
                            headlineContent = { Text(spec.name, fontWeight = FontWeight.SemiBold) },
                            supportingContent = {
                                Text("${shown.size} CPG${if (shown.size == 1) "" else "s"} · ${shown.count { it.hasSummary }} summarised")
                            },
                            trailingContent = { Icon(Icons.Filled.ChevronRight, null) },
                            modifier = Modifier.clickable { push(Screen.SpecialtyList(spec.id)) },
                        )
                    }
                }
            } else {
                val results = lib.search(query)
                if (results.isEmpty()) item { Text("No results for \"$query\"", Modifier.padding(24.dp)) }
                items(results, key = { it.id }) { c -> CpgRow(c, c.id == selectedId) { push(Screen.Detail(c.id)) } }
            }
        }
    }
}

@Composable
fun SpecialtyScreen(id: String, push: (Screen) -> Unit, pop: () -> Unit, selectedId: String?) {
    val lib = LocalLibrary.current
    val items = lib.cpgsIn(id)
    val qCount = items.sumOf { it.mcqs.size }
    val name = lib.specialtyName(id)
    Column(Modifier.fillMaxSize()) {
        Bar(name, pop)
        LazyColumn(Modifier.fillMaxSize()) {
            item {
                Row(Modifier.padding(16.dp, 4.dp), verticalAlignment = Alignment.CenterVertically) {
                    SpecialtyBadge(id, 56)
                    Spacer(Modifier.width(14.dp))
                    Column {
                        Text(name, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
                        Text("${items.size} guidelines · ${items.count { it.hasSummary }} summarised · $qCount MCQs",
                            color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
            if (qCount > 0) item {
                FilledTonalButton(
                    onClick = { push(Screen.Quiz(name, lib.makeQuiz(QuizScope.BySpecialty(id), null))) },
                    modifier = Modifier.fillMaxWidth().padding(16.dp, 8.dp),
                ) {
                    Icon(Icons.Filled.PlayArrow, null); Spacer(Modifier.width(8.dp))
                    Text("Practise all $qCount $name MCQs")
                }
            }
            items(items, key = { it.id }) { c -> CpgRow(c, c.id == selectedId) { push(Screen.Detail(c.id)) } }
        }
    }
}

@Composable
fun DetailScreen(cpgId: String, push: (Screen) -> Unit, pop: () -> Unit, showBack: Boolean) {
    val lib = LocalLibrary.current
    val cpg = lib.cpgs.firstOrNull { it.id == cpgId } ?: run { Text("This guideline is no longer listed.", Modifier.padding(24.dp)); return }
    val context = LocalContext.current
    Column(Modifier.fillMaxSize()) {
        Bar(cpg.title, if (showBack) pop else null) {
            val saved = lib.isBookmarked(cpg.id)
            IconButton(onClick = { lib.toggleBookmark(cpg.id) }) {
                Icon(if (saved) Icons.Filled.Bookmark else Icons.Outlined.BookmarkBorder, if (saved) "Remove bookmark" else "Bookmark")
            }
        }
        Column(Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)) {
            Text(cpg.title, style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            Spacer(Modifier.height(4.dp))
            Text(cpg.editionLabel, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.padding(top = 6.dp)) {
                SpecialtyBadge(cpg.specialty, 26)
                Spacer(Modifier.width(8.dp))
                Text(lib.specialtyName(cpg.specialty), color = specialtyColor(cpg.specialty), fontWeight = FontWeight.SemiBold)
            }
            Spacer(Modifier.height(12.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                if (cpg.mcqs.isNotEmpty()) {
                    Button(onClick = { push(Screen.Quiz(cpg.title, lib.makeQuiz(QuizScope.ByCpg(cpg.id), null))) }) {
                        Icon(Icons.Filled.PlayArrow, null); Spacer(Modifier.width(6.dp)); Text("Practise ${cpg.mcqs.size} MCQs")
                    }
                }
                OutlinedButton(onClick = {
                    context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(cpg.sourceUrl)))
                }) {
                    Icon(Icons.AutoMirrored.Filled.OpenInNew, null); Spacer(Modifier.width(6.dp)); Text("Official CPG")
                }
            }
            Spacer(Modifier.height(16.dp))
            if (cpg.hasSummary) {
                SelectionContainer {
                    Column {
                        cpg.sections.forEach { s ->
                            Text(s.heading, style = MaterialTheme.typography.titleMedium, color = MaterialTheme.colorScheme.primary,
                                fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(top = 12.dp, bottom = 6.dp))
                            s.points.forEach { p ->
                                Row(Modifier.padding(vertical = 4.dp)) {
                                    Box(Modifier.padding(top = 8.dp).size(6.dp).background(MaterialTheme.colorScheme.primary, CircleShape))
                                    Spacer(Modifier.width(10.dp))
                                    Text(p, style = MaterialTheme.typography.bodyLarge)
                                }
                            }
                        }
                    }
                }
                Spacer(Modifier.height(20.dp))
                Text("Summary written for revision from the ${cpg.editionLabel} guideline. Always check the official CPG before using it in practice.",
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            } else {
                Card(Modifier.fillMaxWidth()) {
                    Column(Modifier.padding(16.dp)) {
                        Text("No summary yet", fontWeight = FontWeight.SemiBold)
                        Text("Tap Official CPG to read this guideline in full on the MaHTAS site.")
                    }
                }
            }
            Spacer(Modifier.height(24.dp))
        }
    }
}

@Composable
fun SavedScreen(push: (Screen) -> Unit, selectedId: String?) {
    val lib = LocalLibrary.current
    val saved = lib.cpgs.filter { lib.isBookmarked(it.id) }
    Column(Modifier.fillMaxSize()) {
        Bar("Saved", null)
        if (saved.isEmpty()) {
            Text("Tap the bookmark icon on any guideline to keep it here.", Modifier.padding(24.dp),
                color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        LazyColumn { items(saved, key = { it.id }) { c -> CpgRow(c, c.id == selectedId) { push(Screen.Detail(c.id)) } } }
    }
}

@Composable
fun AboutScreen() {
    val lib = LocalLibrary.current
    val context = LocalContext.current
    fun open(url: String) = context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(url)))
    Column(Modifier.fillMaxSize()) {
        Bar("About", null)
        Column(Modifier.verticalScroll(rememberScrollState()).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Card(Modifier.fillMaxWidth()) {
                Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                    Text("Contents", fontWeight = FontWeight.SemiBold)
                    Text("Guidelines listed: ${lib.cpgs.size}")
                    Text("With key-point summaries: ${lib.cpgs.count { it.hasSummary }}")
                    Text("MCQs: ${lib.questionCount}")
                    Text("Content version: ${lib.version} (${lib.generated})")
                    Text("Online updates: ${lib.updateStatus.value}")
                }
            }
            Text("Important", fontWeight = FontWeight.SemiBold)
            Text("Summaries and MCQs were written as revision aids for the MINTFM entrance test, based on the Malaysian Clinical Practice Guidelines published by MOH Malaysia, the Academy of Medicine of Malaysia and MaHTAS. They are not a substitute for the official guidelines. Check the latest edition before applying anything clinically.")
            Text("Guideline texts are not copied into this app. Use the links to read the full official documents.")
            Text("Official sources", fontWeight = FontWeight.SemiBold)
            TextButton(onClick = { open("https://mymahtas.moh.gov.my/index.php/docman-list/publications/cpg-list") }) { Text("MaHTAS CPG list") }
            TextButton(onClick = { open("https://www.moh.gov.my/index.php/pages/view/3962") }) { Text("MOH Malaysia CPG page") }
            TextButton(onClick = { open("https://www.acadmed.org.my") }) { Text("Academy of Medicine of Malaysia") }
        }
    }
}

// ---------- Quiz ----------

@Composable
fun QuizHomeScreen(push: (Screen) -> Unit) {
    val lib = LocalLibrary.current
    var length by remember { mutableIntStateOf(10) }
    var confirmReset by remember { mutableStateOf(false) }
    val answered = lib.results.size
    val correct = lib.results.count { it.value }
    val missed = lib.results.count { !it.value }
    val total = lib.questionCount
    fun start(title: String, scope: QuizScope) = push(Screen.Quiz(title, lib.makeQuiz(scope, if (length == 0) null else length)))

    Column(Modifier.fillMaxSize()) {
        Bar("MCQ Practice", null)
        LazyColumn(Modifier.fillMaxSize()) {
            item {
                Card(Modifier.fillMaxWidth().padding(16.dp)) {
                    Column(Modifier.padding(16.dp)) {
                        Text("Your progress", fontWeight = FontWeight.SemiBold)
                        Spacer(Modifier.height(8.dp))
                        LinearProgressIndicator(progress = { answered.toFloat() / maxOf(total, 1) }, modifier = Modifier.fillMaxWidth())
                        Spacer(Modifier.height(8.dp))
                        Text("$answered of $total questions attempted")
                        if (answered > 0) Text("Correct on last attempt: $correct (${correct * 100 / answered}%)")
                    }
                }
            }
            item {
                Text("Questions per session", Modifier.padding(horizontal = 16.dp), fontWeight = FontWeight.SemiBold)
                SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth().padding(16.dp, 8.dp)) {
                    val opts = listOf(10, 20, 50, 0)
                    opts.forEachIndexed { i, n ->
                        SegmentedButton(selected = length == n, onClick = { length = n },
                            shape = SegmentedButtonDefaults.itemShape(i, opts.size)) { Text(if (n == 0) "All" else "$n") }
                    }
                }
            }
            item { SectionLabel("Start a quiz") }
            item { QuizStartRow("Mixed: all specialties", Icons.Filled.Shuffle) { start("Mixed quiz", QuizScope.All) } }
            item { QuizStartRow("Questions I haven't tried", Icons.Filled.AutoAwesome) { start("New questions", QuizScope.Unanswered) } }
            item { QuizStartRow("Review my mistakes ($missed)", Icons.Filled.Replay) { start("Review mistakes", QuizScope.Missed) } }
            item { SectionLabel("By specialty") }
            items(lib.specialties, key = { it.id }) { spec ->
                val n = lib.cpgsIn(spec.id).sumOf { it.mcqs.size }
                if (n > 0) QuizStartRow("${spec.name} ($n)", spec.id) { start(spec.name, QuizScope.BySpecialty(spec.id)) }
            }
            if (answered > 0) item {
                TextButton(onClick = { confirmReset = true }, modifier = Modifier.padding(8.dp)) {
                    Text("Reset quiz progress", color = MaterialTheme.colorScheme.error)
                }
            }
            item { Spacer(Modifier.height(16.dp)) }
        }
    }
    if (confirmReset) {
        AlertDialog(
            onDismissRequest = { confirmReset = false },
            title = { Text("Reset all quiz progress?") },
            confirmButton = { TextButton(onClick = { lib.resetProgress(); confirmReset = false }) { Text("Reset") } },
            dismissButton = { TextButton(onClick = { confirmReset = false }) { Text("Cancel") } },
        )
    }
}

@Composable
fun SectionLabel(text: String) {
    Text(text, Modifier.padding(start = 16.dp, top = 16.dp, bottom = 4.dp),
        style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
}

@Composable
fun QuizStartRow(title: String, icon: ImageVector, onClick: () -> Unit) {
    ListItem(
        leadingContent = { Icon(icon, null, tint = MaterialTheme.colorScheme.primary) },
        headlineContent = { Text(title) },
        trailingContent = { Icon(Icons.Filled.PlayArrow, null) },
        modifier = Modifier.clickable(onClick = onClick),
    )
}

@Composable
fun QuizStartRow(title: String, specialtyId: String, onClick: () -> Unit) {
    ListItem(
        leadingContent = { SpecialtyBadge(specialtyId, 36, solid = false) },
        headlineContent = { Text(title) },
        trailingContent = { Icon(Icons.Filled.PlayArrow, null) },
        modifier = Modifier.clickable(onClick = onClick),
    )
}

@Composable
fun QuizScreen(title: String, initialItems: List<QuizItem>, pop: () -> Unit) {
    val lib = LocalLibrary.current
    var items by remember { mutableStateOf(initialItems) }
    var index by remember { mutableIntStateOf(0) }
    var selected by remember { mutableStateOf<Int?>(null) }
    var score by remember { mutableIntStateOf(0) }
    val answers = remember { mutableStateMapOf<String, Int>() }
    var finished by remember { mutableStateOf(false) }

    Column(Modifier.fillMaxSize()) {
        Bar(title, pop)
        when {
            items.isEmpty() -> Text("No questions here yet. Try another set.", Modifier.padding(24.dp))
            finished -> ResultScreen(items, answers, score,
                onRestart = {
                    items = items.map { QuizItem.of(it.mcq, it.cpg) }.shuffled()
                    index = 0; score = 0; answers.clear(); selected = null; finished = false
                },
                onDone = pop)
            else -> {
                val item = items[index]
                Column(
                    Modifier.fillMaxSize().verticalScroll(rememberScrollState()).padding(16.dp)
                        .widthIn(max = 760.dp),
                    verticalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    Row {
                        Text("Question ${index + 1} of ${items.size}", fontWeight = FontWeight.SemiBold,
                            color = MaterialTheme.colorScheme.onSurfaceVariant)
                        Spacer(Modifier.weight(1f))
                        Text("Score $score", fontWeight = FontWeight.SemiBold, color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                    LinearProgressIndicator(progress = { index.toFloat() / items.size }, modifier = Modifier.fillMaxWidth(),
                        color = specialtyColor(item.cpg.specialty))
                    QuestionSpecialtyChip(item.cpg)
                    Text(item.mcq.stem, style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.SemiBold)
                    item.options.forEachIndexed { i, opt ->
                        val state = when {
                            selected == null -> OptState.Idle
                            i == item.correctIndex -> OptState.Correct
                            i == selected -> OptState.Wrong
                            else -> OptState.Dimmed
                        }
                        OptionCard(('A' + i).toString(), opt, state) {
                            if (selected == null) {
                                selected = i
                                answers[item.mcq.id] = i
                                val ok = i == item.correctIndex
                                if (ok) score++
                                lib.record(item.mcq.id, ok)
                            }
                        }
                    }
                    selected?.let { sel ->
                        val ok = sel == item.correctIndex
                        Card(Modifier.fillMaxWidth()) {
                            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                                Text(if (ok) "Correct" else "Incorrect", fontWeight = FontWeight.Bold,
                                    color = if (ok) GoodGreen else BadRed, fontSize = 18.sp)
                                Text(item.mcq.explanation)
                                Text("Source: ${item.cpg.title} (${item.cpg.editionLabel})",
                                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                        Button(onClick = {
                            selected = null
                            if (index + 1 < items.size) index++ else finished = true
                        }, modifier = Modifier.fillMaxWidth().height(52.dp)) {
                            Text(if (index + 1 < items.size) "Next question" else "See results")
                        }
                    }
                    Spacer(Modifier.height(24.dp))
                }
            }
        }
    }
}

val GoodGreen = Color(0xFF2E7D32)
val BadRed = Color(0xFFC62828)

enum class OptState { Idle, Correct, Wrong, Dimmed }

@Composable
fun OptionCard(letter: String, text: String, state: OptState, onClick: () -> Unit) {
    val border = when (state) {
        OptState.Correct -> GoodGreen
        OptState.Wrong -> BadRed
        else -> MaterialTheme.colorScheme.outlineVariant
    }
    val bg = when (state) {
        OptState.Correct -> GoodGreen.copy(alpha = 0.12f)
        OptState.Wrong -> BadRed.copy(alpha = 0.12f)
        else -> MaterialTheme.colorScheme.surfaceContainerLow
    }
    Surface(
        onClick = onClick,
        enabled = state == OptState.Idle,
        shape = RoundedCornerShape(12.dp),
        color = bg,
        border = BorderStroke(1.5.dp, border),
        modifier = Modifier.fillMaxWidth().alpha(if (state == OptState.Dimmed) 0.55f else 1f),
    ) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            Box(Modifier.size(30.dp).background(border.copy(alpha = 0.2f), CircleShape), contentAlignment = Alignment.Center) {
                Text(letter, fontWeight = FontWeight.Bold)
            }
            Spacer(Modifier.width(12.dp))
            Text(text, Modifier.weight(1f), style = MaterialTheme.typography.bodyLarge)
            when (state) {
                OptState.Correct -> Icon(Icons.Filled.CheckCircle, null, tint = GoodGreen)
                OptState.Wrong -> Icon(Icons.Filled.Cancel, null, tint = BadRed)
                else -> {}
            }
        }
    }
}

@Composable
fun ResultScreen(items: List<QuizItem>, answers: Map<String, Int>, score: Int, onRestart: () -> Unit, onDone: () -> Unit) {
    var expanded by remember { mutableStateOf(setOf<String>()) }
    LazyColumn(Modifier.fillMaxSize()) {
        item {
            Column(Modifier.fillMaxWidth().padding(24.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Text("$score / ${items.size}", fontSize = 48.sp, fontWeight = FontWeight.Bold)
                Text("${score * 100 / maxOf(items.size, 1)}% correct", color = MaterialTheme.colorScheme.onSurfaceVariant)
                Spacer(Modifier.height(16.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Button(onClick = onRestart) { Text("Try these again") }
                    OutlinedButton(onClick = onDone) { Text("Done") }
                }
            }
        }
        item { SectionLabel("Review") }
        items(items, key = { it.mcq.id }) { item ->
            val chosen = answers[item.mcq.id]
            val right = chosen == item.correctIndex
            val open = item.mcq.id in expanded
            Column(Modifier.fillMaxWidth().clickable {
                expanded = if (open) expanded - item.mcq.id else expanded + item.mcq.id
            }.padding(16.dp, 10.dp)) {
                Row {
                    Icon(if (right) Icons.Filled.CheckCircle else Icons.Filled.Cancel, null, tint = if (right) GoodGreen else BadRed)
                    Spacer(Modifier.width(10.dp))
                    Text(item.mcq.stem, maxLines = if (open) Int.MAX_VALUE else 3, overflow = TextOverflow.Ellipsis)
                }
                if (open) {
                    Spacer(Modifier.height(8.dp))
                    if (chosen != null && !right) Text("Your answer: ${item.options[chosen]}", color = BadRed)
                    Text("Answer: ${item.options[item.correctIndex]}", color = GoodGreen)
                    Text(item.mcq.explanation, Modifier.padding(top = 4.dp))
                    Text("${item.cpg.title} (${item.cpg.editionLabel})", style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            HorizontalDivider()
        }
    }
}
