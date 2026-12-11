package my.cpgstudy

import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private fun Color.darker(f: Float = 0.75f) = copy(red = red * f, green = green * f, blue = blue * f)

/** Quiz tab home, styled to match the Guidelines home (gradient banner + colour specialty cards). */
@Composable
fun StyledQuizHome(push: (Screen) -> Unit) {
    val lib = LocalLibrary.current
    var length by remember { mutableIntStateOf(10) }
    var confirmReset by remember { mutableStateOf(false) }
    val answered = lib.results.size
    val correct = lib.results.count { it.value }
    val missed = lib.results.count { !it.value }
    val total = lib.questionCount
    val untried = total - lib.cpgs.sumOf { c -> c.mcqs.count { lib.results.containsKey(it.id) } }
    fun start(title: String, scope: QuizScope) = push(Screen.Quiz(title, lib.makeQuiz(scope, if (length == 0) null else length)))

    LazyColumn(
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
        modifier = Modifier.fillMaxSize().statusBarsPadding(),
    ) {
        // Banner
        item {
            Box(
                Modifier.padding(top = 16.dp).fillMaxWidth().clip(RoundedCornerShape(24.dp))
                    .background(Brush.linearGradient(listOf(Color(0xFF00546B), Color(0xFF0A8FA8), Color(0xFF27B3A6))))
                    .padding(20.dp)
            ) {
                Column {
                    Text("Family medicine revision", color = Color.White.copy(alpha = 0.8f), style = MaterialTheme.typography.labelLarge)
                    Text("MCQ Practice", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                    Spacer(Modifier.height(14.dp))
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Ring(answered.toFloat() / maxOf(total, 1), "${answered * 100 / maxOf(total, 1)}%", "tried")
                        Spacer(Modifier.width(16.dp))
                        Ring(if (answered == 0) 0f else correct.toFloat() / answered,
                            if (answered == 0) "–" else "${correct * 100 / answered}%", "correct")
                        Spacer(Modifier.width(16.dp))
                        Column(Modifier.weight(1f)) {
                            Text("$answered of $total MCQs tried", color = Color.White, fontWeight = FontWeight.SemiBold)
                            Text(if (missed > 0) "$missed to review" else "Single best answer questions",
                                color = Color.White.copy(alpha = 0.85f), style = MaterialTheme.typography.bodySmall)
                        }
                    }
                }
            }
        }
        // Session length
        item {
            Text("Questions per session", fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(top = 4.dp))
            Spacer(Modifier.height(8.dp))
            SingleChoiceSegmentedButtonRow(Modifier.fillMaxWidth()) {
                val opts = listOf(10, 20, 50, 0)
                opts.forEachIndexed { i, n ->
                    SegmentedButton(selected = length == n, onClick = { length = n },
                        shape = SegmentedButtonDefaults.itemShape(i, opts.size)) { Text(if (n == 0) "All" else "$n") }
                }
            }
        }
        // Quick starts
        item { Label("Start a quiz") }
        item {
            Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                ModeCard("Mixed", "All specialties", R.drawable.ic_q_mixed, Color(0xFF0A7D96), Modifier.weight(1f)) {
                    start("Mixed quiz", QuizScope.All)
                }
                ModeCard("New", "$untried not tried", R.drawable.ic_q_target, Color(0xFF6A5ACD), Modifier.weight(1f)) {
                    start("New questions", QuizScope.Unanswered)
                }
                ModeCard("Review", "$missed mistakes", R.drawable.ic_q_review, Color(0xFFD9534F), Modifier.weight(1f)) {
                    start("Review mistakes", QuizScope.Missed)
                }
            }
        }
        // Specialties
        item { Label("Quiz by specialty") }
        item { SpecialtyQuizGrid { spec -> start(spec.name, QuizScope.BySpecialty(spec.id)) } }
        if (answered > 0) item {
            TextButton(onClick = { confirmReset = true }) { Text("Reset quiz progress", color = MaterialTheme.colorScheme.error) }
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
private fun Ring(progress: Float, value: String, caption: String) {
    Column(horizontalAlignment = Alignment.CenterHorizontally) {
        Box(contentAlignment = Alignment.Center) {
            CircularProgressIndicator(progress = { progress }, modifier = Modifier.size(58.dp), color = Color.White,
                trackColor = Color.White.copy(alpha = 0.25f), strokeWidth = 5.dp)
            Text(value, color = Color.White, fontWeight = FontWeight.Bold, fontSize = 13.sp)
        }
        Text(caption, color = Color.White.copy(alpha = 0.85f), style = MaterialTheme.typography.labelSmall)
    }
}

@Composable
private fun Label(text: String) {
    Text(text, Modifier.padding(top = 4.dp), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
}

@Composable
private fun ModeCard(title: String, subtitle: String, icon: Int, color: Color, modifier: Modifier, onClick: () -> Unit) {
    Box(
        modifier.height(112.dp).clip(RoundedCornerShape(20.dp))
            .background(Brush.linearGradient(listOf(color, color.darker())))
            .clickable(onClick = onClick).padding(14.dp)
    ) {
        Icon(painterResource(icon), null, tint = Color.White.copy(alpha = 0.2f),
            modifier = Modifier.size(72.dp).align(Alignment.BottomEnd).offset(x = 16.dp, y = 16.dp))
        Icon(painterResource(icon), null, tint = Color.White, modifier = Modifier.size(28.dp))
        Column(Modifier.align(Alignment.BottomStart)) {
            Text(title, color = Color.White, fontWeight = FontWeight.Bold)
            Text(subtitle, color = Color.White.copy(alpha = 0.85f), style = MaterialTheme.typography.bodySmall,
                maxLines = 1, overflow = TextOverflow.Ellipsis)
        }
    }
}

/** Colour cards per specialty with MCQ count and a mastery bar (share answered correctly). */
@Composable
private fun SpecialtyQuizGrid(onClick: (Specialty) -> Unit) {
    val lib = LocalLibrary.current
    val infos = lib.specialties.mapNotNull { s ->
        val qs = lib.cpgsIn(s.id).flatMap { it.mcqs }
        if (qs.isEmpty()) null else Triple(s, qs.size, qs.count { lib.results[it.id] == true })
    }
    BoxWithConstraints {
        val cols = if (maxWidth >= 808.dp) 4 else if (maxWidth >= 528.dp) 3 else 2
        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
            infos.chunked(cols).forEach { row ->
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    row.forEach { (spec, n, right) ->
                        val c = specialtyColor(spec.id)
                        Box(
                            Modifier.weight(1f).height(132.dp).clip(RoundedCornerShape(20.dp))
                                .background(Brush.linearGradient(listOf(c, c.darker())))
                                .clickable { onClick(spec) }.padding(14.dp)
                        ) {
                            Icon(specialtyPainter(spec.id), null, tint = Color.White.copy(alpha = 0.22f),
                                modifier = Modifier.size(84.dp).align(Alignment.BottomEnd).offset(x = 18.dp, y = 10.dp))
                            Row(verticalAlignment = Alignment.CenterVertically) {
                                Icon(specialtyPainter(spec.id), null, tint = Color.White, modifier = Modifier.size(30.dp))
                                Spacer(Modifier.weight(1f))
                                Icon(painterResource(R.drawable.ic_q_play), null, tint = Color.White, modifier = Modifier.size(22.dp))
                            }
                            Column(Modifier.align(Alignment.BottomStart).fillMaxWidth()) {
                                Text(spec.name, color = Color.White, fontWeight = FontWeight.Bold, maxLines = 2,
                                    overflow = TextOverflow.Ellipsis, lineHeight = 18.sp)
                                Text("${plural(n, "MCQ")} · $right correct", color = Color.White.copy(alpha = 0.85f),
                                    style = MaterialTheme.typography.bodySmall)
                                Spacer(Modifier.height(6.dp))
                                LinearProgressIndicator(progress = { right.toFloat() / n }, color = Color.White,
                                    trackColor = Color.White.copy(alpha = 0.3f), modifier = Modifier.fillMaxWidth(0.8f).height(4.dp))
                            }
                        }
                    }
                    repeat(cols - row.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
}

/** Specialty chip shown above each quiz question. */
@Composable
fun QuestionSpecialtyChip(cpg: Cpg) {
    val c = specialtyColor(cpg.specialty)
    Row(
        Modifier.background(c.copy(alpha = 0.12f), RoundedCornerShape(50)).padding(start = 4.dp, end = 12.dp, top = 4.dp, bottom = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        SpecialtyBadge(cpg.specialty, 26)
        Spacer(Modifier.width(8.dp))
        Text(cpg.title.removePrefix("Management of "), color = c, fontWeight = FontWeight.SemiBold,
            style = MaterialTheme.typography.labelLarge, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

/**
 * Full explanation after answering: your answer and why it is wrong, the correct answer and why,
 * why the other options are wrong, and the key points of the guideline section the question tests.
 */
@Composable
fun AnswerFeedback(item: QuizItem, chosen: Int?, onOpenGuideline: (() -> Unit)?) {
    val ok = chosen == item.correctIndex
    val green = Color(0xFF2E7D32)
    val red = Color(0xFFC62828)
    var showOthers by remember(item.mcq.id) { mutableStateOf(false) }
    val letter = { i: Int -> ('A' + i).toString() }

    Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Text(if (ok) "Correct" else "Incorrect", fontWeight = FontWeight.Bold, color = if (ok) green else red, fontSize = 20.sp)

        if (chosen != null && !ok) {
            ExplainBox(red, "Your answer: ${letter(chosen)}. ${item.options[chosen]}", "Why it's wrong",
                item.why.getOrNull(chosen).orEmpty().ifBlank { "This option doesn't match the guideline recommendation." })
        }
        ExplainBox(green, "Correct answer: ${letter(item.correctIndex)}. ${item.options[item.correctIndex]}", "Explanation",
            item.mcq.explanation)

        val others = item.options.indices.filter { it != item.correctIndex && it != chosen && item.why.getOrNull(it).orEmpty().isNotBlank() }
        if (others.isNotEmpty()) {
            Surface(onClick = { showOthers = !showOthers }, shape = RoundedCornerShape(14.dp),
                color = MaterialTheme.colorScheme.surfaceContainerLow) {
                Column(Modifier.padding(14.dp).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text((if (showOthers) "▾ " else "▸ ") + "Why the other options are wrong", fontWeight = FontWeight.SemiBold)
                    if (showOthers) others.forEach { i ->
                        Column {
                            Text("${letter(i)}. ${item.options[i]}", fontWeight = FontWeight.Medium)
                            Text(item.why[i], style = MaterialTheme.typography.bodyMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }
        }

        val section = item.cpg.sections.firstOrNull { it.heading == item.mcq.section }
        val c = specialtyColor(item.cpg.specialty)
        Surface(shape = RoundedCornerShape(14.dp), color = c.copy(alpha = 0.08f),
            border = androidx.compose.foundation.BorderStroke(1.dp, c.copy(alpha = 0.3f))) {
            Column(Modifier.padding(14.dp).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    SpecialtyBadge(item.cpg.specialty, 28)
                    Spacer(Modifier.width(8.dp))
                    Column {
                        Text("From the guideline", style = MaterialTheme.typography.labelMedium, color = c)
                        Text("${item.cpg.title} (${item.cpg.editionLabel})", fontWeight = FontWeight.SemiBold,
                            style = MaterialTheme.typography.bodyMedium)
                    }
                }
                if (section != null) {
                    Text(section.heading, fontWeight = FontWeight.Bold, color = c, modifier = Modifier.padding(top = 4.dp))
                    section.points.forEach { p ->
                        Row {
                            Text("•  ", color = c, fontWeight = FontWeight.Bold)
                            Text(p, style = MaterialTheme.typography.bodyMedium)
                        }
                    }
                }
                if (onOpenGuideline != null) {
                    TextButton(onClick = onOpenGuideline, contentPadding = PaddingValues(0.dp)) {
                        Text("Open full key points for this CPG", color = c, fontWeight = FontWeight.SemiBold)
                    }
                }
            }
        }
    }
}

@Composable
private fun ExplainBox(color: Color, title: String, label: String, body: String) {
    Surface(shape = RoundedCornerShape(14.dp), color = color.copy(alpha = 0.08f),
        border = androidx.compose.foundation.BorderStroke(1.5.dp, color.copy(alpha = 0.6f))) {
        Column(Modifier.padding(14.dp).fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(4.dp)) {
            Text(title, fontWeight = FontWeight.Bold, color = color)
            Text(label, style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.onSurfaceVariant)
            Text(body, style = MaterialTheme.typography.bodyLarge)
        }
    }
}
