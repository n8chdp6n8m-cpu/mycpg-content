package my.cpgstudy

import android.content.Context
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import org.json.JSONArray
import org.json.JSONObject

data class Specialty(val id: String, val name: String)

data class Section(val heading: String, val points: List<String>)

data class Mcq(
    val id: String,
    val stem: String,
    val options: List<String>,
    val answer: Int,
    val explanation: String,
    /** Heading of the summary section this question tests (may be blank). */
    val section: String = "",
    /** Why each option is wrong, same order as [options]; blank for the correct one. */
    val why: List<String> = emptyList(),
)

data class Cpg(
    val id: String,
    val title: String,
    val edition: String,
    val year: Int,
    val specialty: String,
    val fmCore: Boolean,
    val sourceUrl: String,
    val sections: List<Section>,
    val mcqs: List<Mcq>,
) {
    val hasSummary get() = sections.isNotEmpty()
    val editionLabel get() = if (edition == year.toString()) "$year" else "$edition, $year"
}

/** A question in a quiz session with shuffled options. */
data class QuizItem(val mcq: Mcq, val cpg: Cpg, val options: List<String>, val correctIndex: Int, val why: List<String>) {
    companion object {
        fun of(mcq: Mcq, cpg: Cpg): QuizItem {
            val order = mcq.options.indices.shuffled()
            return QuizItem(mcq, cpg, order.map { mcq.options[it] }, order.indexOf(mcq.answer),
                order.map { mcq.why.getOrNull(it).orEmpty() })
        }
    }
}

sealed interface QuizScope {
    data object All : QuizScope
    data object Unanswered : QuizScope
    data object Missed : QuizScope
    data class BySpecialty(val id: String) : QuizScope
    data class ByCpg(val id: String) : QuizScope
}

private fun JSONArray.strings() = List(length()) { getString(it) }
private inline fun <T> JSONArray.objects(f: (JSONObject) -> T) = List(length()) { f(getJSONObject(it)) }

/** Parsed content file (bundled in assets, cached from the online repository, or freshly downloaded). */
class Content(val contentVersion: Long, val version: String, val generated: String,
              val specialties: List<Specialty>, val cpgs: List<Cpg>) {
    companion object {
        fun parse(text: String): Content {
            val root = JSONObject(text)
            return Content(
                contentVersion = root.optLong("contentVersion", 0L),
                version = root.getString("version"),
                generated = root.getString("generated"),
                specialties = root.getJSONArray("specialties").objects { Specialty(it.getString("id"), it.getString("name")) },
                cpgs = root.getJSONArray("cpgs").objects { c ->
                    Cpg(
                        id = c.getString("id"),
                        title = c.getString("title"),
                        edition = c.getString("edition"),
                        year = c.getInt("year"),
                        specialty = c.getString("specialty"),
                        fmCore = c.getBoolean("fmCore"),
                        sourceUrl = c.getString("sourceURL"),
                        sections = c.getJSONArray("sections").objects { s ->
                            Section(s.getString("heading"), s.getJSONArray("points").strings())
                        },
                        mcqs = c.getJSONArray("mcqs").objects { m ->
                            Mcq(m.getString("id"), m.getString("stem"), m.getJSONArray("options").strings(),
                                m.getInt("answer"), m.getString("explanation"), m.optString("section", ""),
                                m.optJSONArray("why")?.strings() ?: emptyList())
                        },
                    )
                },
            )
        }
    }
}

const val CONTENT_URL = "https://raw.githubusercontent.com/n8chdp6n8m-cpu/mycpg-content/main/cpgs.json"

class Library(private val context: Context) {
    private val content = mutableStateOf(loadLocal())
    val version get() = content.value.version
    val generated get() = content.value.generated
    val contentVersion get() = content.value.contentVersion
    val specialties get() = content.value.specialties
    val cpgs get() = content.value.cpgs

    private val prefs = context.getSharedPreferences("mycpg", Context.MODE_PRIVATE)
    val bookmarks = mutableStateMapOf<String, Boolean>()
    val results = mutableStateMapOf<String, Boolean>()
    val homeStyle = mutableStateOf(HomeStyle.Bold)
    /** Human-readable status of the last online check, shown on the About screen. */
    val updateStatus = mutableStateOf(prefs.getString("updateStatus", "Not checked yet") ?: "Not checked yet")

    fun setHomeStyle(style: HomeStyle) {
        homeStyle.value = style
    }

    private val cacheFile get() = java.io.File(context.filesDir, "cpgs-online.json")

    private fun loadLocal(): Content {
        val bundled = Content.parse(context.assets.open("cpgs.json").bufferedReader().use { it.readText() })
        val cached = runCatching { Content.parse(cacheFile.readText()) }.getOrNull()
        return if (cached != null && cached.contentVersion > bundled.contentVersion) cached else bundled
    }

    /**
     * Downloads the latest content file in the background. If it is newer than what is loaded,
     * it is cached on the phone and shown straight away. [onUpdated] runs on the main thread.
     */
    fun checkForUpdates(onUpdated: (Content) -> Unit) {
        val main = android.os.Handler(android.os.Looper.getMainLooper())
        Thread {
            val status = try {
                val conn = (java.net.URL(CONTENT_URL).openConnection() as java.net.HttpURLConnection).apply {
                    connectTimeout = 8000; readTimeout = 15000; useCaches = false
                    setRequestProperty("Cache-Control", "no-cache")
                }
                val text = conn.inputStream.bufferedReader().use { it.readText() }
                conn.disconnect()
                val fresh = Content.parse(text)
                if (fresh.cpgs.isEmpty()) error("empty content")
                if (fresh.contentVersion > content.value.contentVersion) {
                    cacheFile.writeText(text)
                    main.post { content.value = fresh; onUpdated(fresh) }
                    "Updated to content ${fresh.generated}"
                } else "Up to date"
            } catch (e: Exception) {
                "Offline or unavailable (${e.javaClass.simpleName})"
            }
            val stamp = java.text.SimpleDateFormat("d MMM yyyy, h:mm a", java.util.Locale.UK).format(java.util.Date())
            val full = "$status · checked $stamp"
            prefs.edit().putString("updateStatus", full).apply()
            main.post { updateStatus.value = full }
        }.start()
    }

    init {
        prefs.getStringSet("bookmarks", emptySet())!!.forEach { bookmarks[it] = true }
        prefs.getStringSet("correct", emptySet())!!.forEach { results[it] = true }
        prefs.getStringSet("wrong", emptySet())!!.forEach { results[it] = false }
    }

    fun cpgsIn(specialtyId: String): List<Cpg> = cpgs.filter { it.specialty == specialtyId }
        .sortedWith(compareBy<Cpg>({ if (it.hasSummary) 0 else 1 }, { -it.year }, { it.title }))

    fun specialtyName(id: String) = specialties.firstOrNull { it.id == id }?.name ?: id

    val questionCount get() = cpgs.sumOf { it.mcqs.size }

    fun search(text: String): List<Cpg> {
        val t = text.trim().lowercase()
        if (t.isEmpty()) return emptyList()
        return cpgs.filter { c ->
            c.title.lowercase().contains(t) || c.sections.any { s ->
                s.heading.lowercase().contains(t) || s.points.any { it.lowercase().contains(t) }
            }
        }
    }

    fun isBookmarked(id: String) = bookmarks[id] == true

    fun toggleBookmark(id: String) {
        if (isBookmarked(id)) bookmarks.remove(id) else bookmarks[id] = true
        prefs.edit().putStringSet("bookmarks", bookmarks.keys.toSet()).apply()
    }

    fun record(questionId: String, correct: Boolean) {
        results[questionId] = correct
        saveResults()
    }

    fun resetProgress() {
        results.clear()
        saveResults()
    }

    private fun saveResults() {
        prefs.edit()
            .putStringSet("correct", results.filterValues { it }.keys.toSet())
            .putStringSet("wrong", results.filterValues { !it }.keys.toSet())
            .apply()
    }

    fun makeQuiz(scope: QuizScope, limit: Int?): List<QuizItem> {
        val pairs = cpgs.flatMap { c -> c.mcqs.map { it to c } }.filter { (m, c) ->
            when (scope) {
                QuizScope.All -> true
                QuizScope.Unanswered -> results[m.id] == null
                QuizScope.Missed -> results[m.id] == false
                is QuizScope.BySpecialty -> c.specialty == scope.id
                is QuizScope.ByCpg -> c.id == scope.id
            }
        }.shuffled()
        return (if (limit != null) pairs.take(limit) else pairs).map { (m, c) -> QuizItem.of(m, c) }
    }
}
