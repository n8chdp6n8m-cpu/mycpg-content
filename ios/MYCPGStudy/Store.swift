import Foundation
import Observation

@Observable
final class Store {
    let library: CPGLibrary
    private(set) var bookmarks: Set<String>
    /// Last result for each question id: true = correct.
    private(set) var results: [String: Bool]

    private static let bookmarksKey = "bookmarks"
    private static let resultsKey = "quizResults"

    init() {
        if let url = Bundle.main.url(forResource: "cpgs", withExtension: "json"),
           let data = try? Data(contentsOf: url),
           let lib = try? JSONDecoder().decode(CPGLibrary.self, from: data) {
            library = lib
        } else {
            library = CPGLibrary(version: "0", generated: "", specialties: [], cpgs: [])
        }
        let defaults = UserDefaults.standard
        bookmarks = Set(defaults.stringArray(forKey: Self.bookmarksKey) ?? [])
        results = (defaults.dictionary(forKey: Self.resultsKey) as? [String: Bool]) ?? [:]
    }

    // MARK: Lookup

    func cpgs(in specialty: Specialty) -> [CPG] {
        library.cpgs
            .filter { $0.specialty == specialty.id }
            .sorted { ($0.hasSummary ? 0 : 1, -$0.year, $0.title) < ($1.hasSummary ? 0 : 1, -$1.year, $1.title) }
    }

    func specialty(for cpg: CPG) -> Specialty? {
        library.specialties.first { $0.id == cpg.specialty }
    }

    func cpg(forQuestion id: String) -> CPG? {
        library.cpgs.first { c in c.mcqs.contains { $0.id == id } }
    }

    var allQuestionCount: Int { library.cpgs.reduce(0) { $0 + $1.mcqs.count } }

    func search(_ text: String) -> [CPG] {
        let t = text.trimmingCharacters(in: .whitespaces).lowercased()
        guard !t.isEmpty else { return [] }
        return library.cpgs.filter { c in
            c.title.lowercased().contains(t)
            || c.sections.contains { s in
                s.heading.lowercased().contains(t) || s.points.contains { $0.lowercased().contains(t) }
            }
        }
    }

    // MARK: Bookmarks

    func isBookmarked(_ cpg: CPG) -> Bool { bookmarks.contains(cpg.id) }

    func toggleBookmark(_ cpg: CPG) {
        if bookmarks.contains(cpg.id) { bookmarks.remove(cpg.id) } else { bookmarks.insert(cpg.id) }
        UserDefaults.standard.set(Array(bookmarks), forKey: Self.bookmarksKey)
    }

    // MARK: Quiz

    func record(_ questionID: String, correct: Bool) {
        results[questionID] = correct
        UserDefaults.standard.set(results, forKey: Self.resultsKey)
    }

    func resetProgress() {
        results = [:]
        UserDefaults.standard.removeObject(forKey: Self.resultsKey)
    }

    var answeredCount: Int { results.count }
    var correctCount: Int { results.values.filter { $0 }.count }
    var missedIDs: [String] { results.filter { !$0.value }.map(\.key) }

    func makeQuiz(scope: QuizScope, limit: Int?) -> [QuizItem] {
        var pairs: [(MCQ, CPG)] = []
        for c in library.cpgs {
            for m in c.mcqs {
                switch scope {
                case .all: pairs.append((m, c))
                case .specialty(let id): if c.specialty == id { pairs.append((m, c)) }
                case .cpg(let id): if c.id == id { pairs.append((m, c)) }
                case .missed: if results[m.id] == false { pairs.append((m, c)) }
                case .unanswered: if results[m.id] == nil { pairs.append((m, c)) }
                }
            }
        }
        pairs.shuffle()
        if let limit { pairs = Array(pairs.prefix(limit)) }
        return pairs.map { QuizItem(mcq: $0.0, cpg: $0.1) }
    }
}

enum QuizScope: Hashable {
    case all
    case specialty(String)
    case cpg(String)
    case missed
    case unanswered
}
