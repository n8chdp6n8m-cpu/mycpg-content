package my.cpgstudy

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.painter.Painter
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Which home-screen design to show. */
enum class HomeStyle(val label: String) { Tiles("Tiles"), Bold("Bold"), Launcher("Icons") }

// ---------- Specialty identity: colour + medical icon (Material Symbols, Apache 2.0) ----------

fun specialtyColor(id: String): Color = when (id) {
    "cardio" -> Color(0xFFD64545)
    "endo" -> Color(0xFFE08A1E)
    "resp" -> Color(0xFF2F86D6)
    "infect" -> Color(0xFF2E9963)
    "psych" -> Color(0xFF8A57C7)
    "neuro" -> Color(0xFF4C5FC4)
    "renal" -> Color(0xFF15939A)
    "rheum" -> Color(0xFFC46A2E)
    "womens" -> Color(0xFFD2508C)
    "paeds" -> Color(0xFFD99A0B)
    "cancer" -> Color(0xFFA9448F)
    "lifestyle" -> Color(0xFF5E9C2F)
    "haem" -> Color(0xFFB4303F)
    "eye" -> Color(0xFF1F96BD)
    "dental" -> Color(0xFF5878A0)
    else -> Color(0xFF006B88)
}

@Composable
fun specialtyPainter(id: String): Painter = painterResource(
    when (id) {
        "cardio" -> R.drawable.ic_cardio
        "endo" -> R.drawable.ic_endo
        "resp" -> R.drawable.ic_resp
        "infect" -> R.drawable.ic_infect
        "psych" -> R.drawable.ic_psych
        "neuro" -> R.drawable.ic_neuro
        "renal" -> R.drawable.ic_renal
        "rheum" -> R.drawable.ic_rheum
        "womens" -> R.drawable.ic_womens
        "paeds" -> R.drawable.ic_paeds
        "cancer" -> R.drawable.ic_cancer
        "lifestyle" -> R.drawable.ic_lifestyle
        "haem" -> R.drawable.ic_haem
        "eye" -> R.drawable.ic_eye
        "dental" -> R.drawable.ic_dental
        else -> R.drawable.ic_stethoscope
    }
)

/** Specialty icon in a coloured badge. */
@Composable
fun SpecialtyBadge(id: String, size: Int = 44, solid: Boolean = true) {
    val c = specialtyColor(id)
    Box(
        Modifier.size(size.dp).background(if (solid) c else c.copy(alpha = 0.14f), RoundedCornerShape((size * 0.3f).dp)),
        contentAlignment = Alignment.Center,
    ) {
        Icon(specialtyPainter(id), null, tint = if (solid) Color.White else c, modifier = Modifier.size((size * 0.58f).dp))
    }
}

private data class SpecInfo(val spec: Specialty, val count: Int, val summarised: Int, val mcqs: Int)

@Composable
private fun specInfos(summarisedOnly: Boolean): List<SpecInfo> {
    val lib = LocalLibrary.current
    return lib.specialties.mapNotNull { s ->
        val all = lib.cpgsIn(s.id)
        val shown = if (summarisedOnly) all.filter { it.hasSummary } else all
        if (shown.isEmpty()) null else SpecInfo(s, shown.size, shown.count { it.hasSummary }, shown.sumOf { it.mcqs.size })
    }
}

/** Shared home shell: header + search; when searching, shows results instead of the specialty layout. */
@Composable
fun StyledHome(style: HomeStyle, push: (Screen) -> Unit, selectedId: String?, startQuiz: () -> Unit) {
    val lib = LocalLibrary.current
    var query by remember { mutableStateOf("") }
    LazyColumn(
        contentPadding = PaddingValues(start = 16.dp, end = 16.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
        modifier = Modifier.fillMaxSize().statusBarsPadding(),
    ) {
        item { HomeHeader(style, lib, startQuiz) }
        item { SearchBox(query) { query = it } }
        if (query.isNotBlank()) {
            val results = lib.search(query)
            if (results.isEmpty()) item { Text("No results for \"$query\"", Modifier.padding(8.dp)) }
            items(results, key = { it.id }) { c -> SearchResultRow(c, c.id == selectedId) { push(Screen.Detail(c.id)) } }
        } else {
            when (style) {
                HomeStyle.Tiles -> { item { GroupLabel("Specialties") }; item { TilesContent(push) } }
                HomeStyle.Bold -> {
                    item { GroupLabel("Suggested to start") }
                    item { ContinueCard(push) }
                    item { GroupLabel("Latest CPGs") }
                    item { LatestRow(push) }
                    item { GroupLabel("Browse by specialty") }
                    item { BoldContent(push) }
                }
                HomeStyle.Launcher -> { item { ContinueCard(push) }; item { GroupLabel("Specialties") }; item { LauncherContent(push) } }
            }
        }
    }
}

@Composable
private fun SearchBox(query: String, onChange: (String) -> Unit) {
    TextField(
        value = query, onValueChange = onChange,
        placeholder = { Text("Search guidelines and key points") },
        leadingIcon = { Icon(painterResource(R.drawable.ic_search), null) },
        singleLine = true,
        shape = RoundedCornerShape(16.dp),
        colors = TextFieldDefaults.colors(
            focusedIndicatorColor = Color.Transparent, unfocusedIndicatorColor = Color.Transparent,
            unfocusedContainerColor = MaterialTheme.colorScheme.surfaceContainerHigh,
            focusedContainerColor = MaterialTheme.colorScheme.surfaceContainerHigh,
        ),
        modifier = Modifier.fillMaxWidth(),
    )
}

@Composable
private fun SearchResultRow(c: Cpg, selected: Boolean, onClick: () -> Unit) {
    Surface(
        onClick = onClick, shape = RoundedCornerShape(14.dp),
        color = if (selected) MaterialTheme.colorScheme.secondaryContainer else MaterialTheme.colorScheme.surfaceContainerLow,
    ) {
        Row(Modifier.padding(12.dp), verticalAlignment = Alignment.CenterVertically) {
            SpecialtyBadge(c.specialty, 36, solid = false)
            Spacer(Modifier.width(12.dp))
            Column(Modifier.weight(1f)) {
                Text(c.title, fontWeight = FontWeight.Medium)
                Text(c.editionLabel, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

// ---------- Headers ----------

@Composable
private fun HomeHeader(style: HomeStyle, lib: Library, startQuiz: () -> Unit) {
    val total = lib.questionCount
    val answered = lib.results.size
    val correct = lib.results.count { it.value }
    when (style) {
        HomeStyle.Tiles -> Column(Modifier.padding(top = 20.dp, bottom = 4.dp)) {
            Text("Family medicine revision", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.primary)
            Text("Malaysian CPGs", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
            Text("${lib.cpgs.size} guidelines · ${lib.cpgs.count { it.hasSummary }} summarised · $total MCQs",
                color = MaterialTheme.colorScheme.onSurfaceVariant)
        }
        HomeStyle.Bold -> Box(
            Modifier.padding(top = 16.dp).fillMaxWidth().clip(RoundedCornerShape(24.dp))
                .background(Brush.linearGradient(listOf(Color(0xFF00546B), Color(0xFF0A8FA8), Color(0xFF27B3A6))))
                .padding(20.dp)
        ) {
            Column {
                Text("Family medicine revision", color = Color.White.copy(alpha = 0.8f), style = MaterialTheme.typography.labelLarge)
                Text("Malaysian CPGs", color = Color.White, style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
                Spacer(Modifier.height(14.dp))
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(contentAlignment = Alignment.Center) {
                        CircularProgressIndicator(
                            progress = { answered.toFloat() / maxOf(total, 1) }, modifier = Modifier.size(64.dp),
                            color = Color.White, trackColor = Color.White.copy(alpha = 0.25f), strokeWidth = 6.dp,
                        )
                        Text("${answered * 100 / maxOf(total, 1)}%", color = Color.White, fontWeight = FontWeight.Bold)
                    }
                    Spacer(Modifier.width(16.dp))
                    Column(Modifier.weight(1f)) {
                        Text("$answered of $total MCQs tried", color = Color.White, fontWeight = FontWeight.SemiBold)
                        Text(if (answered == 0) "Start with a quick 10-question quiz" else "$correct correct so far",
                            color = Color.White.copy(alpha = 0.85f), style = MaterialTheme.typography.bodySmall)
                    }
                    FilledTonalButton(onClick = startQuiz, colors = ButtonDefaults.filledTonalButtonColors(
                        containerColor = Color.White, contentColor = Color(0xFF00546B))) { Text("Quiz") }
                }
            }
        }
        HomeStyle.Launcher -> Row(Modifier.padding(top = 20.dp, bottom = 4.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("Good day, Doctor", style = MaterialTheme.typography.labelLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Text("Malaysian CPGs", style = MaterialTheme.typography.headlineMedium, fontWeight = FontWeight.Bold)
            }
            Surface(onClick = startQuiz, shape = RoundedCornerShape(16.dp), color = MaterialTheme.colorScheme.primaryContainer) {
                Row(Modifier.padding(horizontal = 14.dp, vertical = 10.dp), verticalAlignment = Alignment.CenterVertically) {
                    Icon(painterResource(R.drawable.ic_tab_quiz), null, Modifier.size(20.dp))
                    Spacer(Modifier.width(6.dp))
                    Text("Quick quiz", fontWeight = FontWeight.SemiBold)
                }
            }
        }
    }
}

// ---------- Variation A: soft colour tiles ----------


@Composable
private fun TilesContent(push: (Screen) -> Unit) {
    // Rendered as rows inside one grid item so the grid can share the header with other styles.
    val infos = specInfos(false)
    BoxWithConstraints {
        val cols = if (maxWidth >= 808.dp) 4 else if (maxWidth >= 528.dp) 3 else 2
        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
            infos.chunked(cols).forEach { row ->
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    row.forEach { info ->
                        val c = specialtyColor(info.spec.id)
                        Surface(
                            onClick = { push(Screen.SpecialtyList(info.spec.id)) },
                            shape = RoundedCornerShape(20.dp),
                            color = c.copy(alpha = 0.10f),
                            border = BorderStroke(1.dp, c.copy(alpha = 0.18f)),
                            modifier = Modifier.weight(1f).height(138.dp),
                        ) {
                            Column(Modifier.padding(14.dp)) {
                                SpecialtyBadge(info.spec.id, 44)
                                Spacer(Modifier.weight(1f))
                                Text(info.spec.name, fontWeight = FontWeight.SemiBold, maxLines = 2,
                                    overflow = TextOverflow.Ellipsis, lineHeight = 18.sp)
                                Text("${plural(info.count, "CPG")} · ${plural(info.mcqs, "MCQ")}", style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    }
                    repeat(cols - row.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
}

// ---------- Variation B: bold gradient cards ----------


@Composable
private fun BoldContent(push: (Screen) -> Unit) {
    val infos = specInfos(false)
    BoxWithConstraints {
        val cols = if (maxWidth >= 808.dp) 4 else if (maxWidth >= 528.dp) 3 else 2
        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
            infos.chunked(cols).forEach { row ->
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    row.forEach { info ->
                        val c = specialtyColor(info.spec.id)
                        Box(
                            Modifier.weight(1f).height(118.dp).clip(RoundedCornerShape(20.dp))
                                .background(Brush.linearGradient(listOf(c, c.copy(red = c.red * 0.75f, green = c.green * 0.75f, blue = c.blue * 0.75f))))
                                .clickable { push(Screen.SpecialtyList(info.spec.id)) }
                                .padding(14.dp)
                        ) {
                            Icon(specialtyPainter(info.spec.id), null, tint = Color.White.copy(alpha = 0.22f),
                                modifier = Modifier.size(84.dp).align(Alignment.BottomEnd).offset(x = 18.dp, y = 18.dp))
                            Icon(specialtyPainter(info.spec.id), null, tint = Color.White, modifier = Modifier.size(30.dp))
                            Column(Modifier.align(Alignment.BottomStart)) {
                                Text(info.spec.name, color = Color.White, fontWeight = FontWeight.Bold, maxLines = 2,
                                    overflow = TextOverflow.Ellipsis, lineHeight = 18.sp)
                                Text(plural(info.count, "CPG"), color = Color.White.copy(alpha = 0.85f), style = MaterialTheme.typography.bodySmall)
                            }
                        }
                    }
                    repeat(cols - row.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
}

// ---------- Variation C: launcher-style icon grid ----------


@Composable
private fun LauncherContent(push: (Screen) -> Unit) {
    val infos = specInfos(false)
    BoxWithConstraints {
        val cols = if (maxWidth >= 560.dp) 6 else 4
        Column(verticalArrangement = Arrangement.spacedBy(18.dp)) {
            infos.chunked(cols).forEach { row ->
                Row {
                    row.forEach { info ->
                        val c = specialtyColor(info.spec.id)
                        Column(
                            Modifier.weight(1f).clip(RoundedCornerShape(12.dp)).clickable { push(Screen.SpecialtyList(info.spec.id)) }
                                .padding(vertical = 4.dp),
                            horizontalAlignment = Alignment.CenterHorizontally,
                        ) {
                            Box(
                                Modifier.size(60.dp).background(
                                    Brush.verticalGradient(listOf(c.copy(alpha = 0.85f), c)), RoundedCornerShape(18.dp)),
                                contentAlignment = Alignment.Center,
                            ) {
                                Icon(specialtyPainter(info.spec.id), null, tint = Color.White, modifier = Modifier.size(34.dp))
                            }
                            Spacer(Modifier.height(6.dp))
                            Text(shortName(info.spec), style = MaterialTheme.typography.labelMedium, textAlign = TextAlign.Center,
                                maxLines = 2, overflow = TextOverflow.Ellipsis)
                        }
                    }
                    repeat(cols - row.size) { Spacer(Modifier.weight(1f)) }
                }
            }
        }
    }
}

@Composable
private fun LatestRow(push: (Screen) -> Unit) {
    val lib = LocalLibrary.current
    val latest = lib.cpgs.sortedWith(compareBy<Cpg>({ -it.year }, { if (it.hasSummary) 0 else 1 })).take(8)
    androidx.compose.foundation.lazy.LazyRow(
        horizontalArrangement = Arrangement.spacedBy(12.dp),
        modifier = Modifier.fillMaxWidth(),
    ) {
        items(latest, key = { it.id }) { c ->
            val col = specialtyColor(c.specialty)
            Surface(
                onClick = { push(Screen.Detail(c.id)) }, shape = RoundedCornerShape(18.dp),
                color = MaterialTheme.colorScheme.surfaceContainerLow,
                border = BorderStroke(1.dp, col.copy(alpha = 0.25f)),
                modifier = Modifier.width(196.dp).height(150.dp),
            ) {
                Column(Modifier.padding(14.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        SpecialtyBadge(c.specialty, 34)
                        Spacer(Modifier.weight(1f))
                        Surface(shape = RoundedCornerShape(8.dp), color = col.copy(alpha = 0.14f)) {
                            Text("${c.year}", Modifier.padding(horizontal = 8.dp, vertical = 2.dp), color = col,
                                fontWeight = FontWeight.Bold, style = MaterialTheme.typography.labelMedium)
                        }
                    }
                    Spacer(Modifier.height(10.dp))
                    Text(c.title.removePrefix("Management of ").removePrefix("CPG "), fontWeight = FontWeight.SemiBold,
                        maxLines = 3, overflow = TextOverflow.Ellipsis, lineHeight = 18.sp)
                    Spacer(Modifier.weight(1f))
                    Text(if (c.hasSummary) "Key points · ${plural(c.mcqs.size, "MCQ")}" else c.edition,
                        style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant, maxLines = 1)
                }
            }
        }
    }
}

@Composable
private fun ContinueCard(push: (Screen) -> Unit) {
    val lib = LocalLibrary.current
    val order = listOf("htn", "t2dm", "lipid", "asthma", "mdd", "tb", "dengue", "ckd", "copd", "hf", "cvdprev", "dip", "obesity", "thyroid", "gout")
    val untried = order.mapNotNull { id -> lib.cpgs.firstOrNull { it.id == id } }
        .firstOrNull { c -> c.mcqs.any { lib.results[it.id] == null } }
    val pick = lib.cpgs.firstOrNull { lib.isBookmarked(it.id) } ?: untried ?: lib.cpgs.firstOrNull { it.hasSummary } ?: return
    Surface(onClick = { push(Screen.Detail(pick.id)) }, shape = RoundedCornerShape(20.dp),
        color = MaterialTheme.colorScheme.surfaceContainerHigh) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically) {
            SpecialtyBadge(pick.specialty, 48)
            Spacer(Modifier.width(14.dp))
            Column(Modifier.weight(1f)) {
                Text(if (lib.isBookmarked(pick.id)) "From your saved list" else "Core family medicine CPG",
                    style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.primary)
                Text(pick.title, fontWeight = FontWeight.SemiBold, maxLines = 2, overflow = TextOverflow.Ellipsis)
                Text("${pick.editionLabel} · ${pick.mcqs.size} MCQs", style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}

private fun shortName(s: Specialty) = when (s.id) {
    "endo" -> "Endocrine"
    "infect" -> "Infectious"
    "psych" -> "Psychiatry"
    "rheum" -> "Rheum & MSK"
    "womens" -> "Women's Health"
    "paeds" -> "Paediatrics"
    "lifestyle" -> "Lifestyle"
    "dental" -> "Dental"
    else -> s.name
}

@Composable
private fun GroupLabel(text: String) {
    Text(text, Modifier.padding(top = 8.dp), style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.SemiBold)
}

fun plural(n: Int, word: String) = if (n == 1) "1 $word" else "$n ${word}s"
