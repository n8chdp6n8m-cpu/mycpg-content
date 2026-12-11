import Foundation

struct CPGLibrary: Codable {
    let version: String
    let generated: String
    let specialties: [Specialty]
    let cpgs: [CPG]
}

struct Specialty: Codable, Identifiable, Hashable {
    let id: String
    let name: String
    let icon: String
}

struct SummarySection: Codable, Hashable {
    let heading: String
    let points: [String]
}

struct MCQ: Codable, Identifiable, Hashable {
    let id: String
    let stem: String
    let options: [String]
    let answer: Int
    let explanation: String
}

struct CPG: Codable, Identifiable, Hashable {
    let id: String
    let title: String
    let edition: String
    let year: Int
    let specialty: String
    let fmCore: Bool
    let sourceURL: String
    let sections: [SummarySection]
    let mcqs: [MCQ]

    var hasSummary: Bool { !sections.isEmpty }
    var editionLabel: String {
        edition == String(year) ? "\(year)" : "\(edition), \(year)"
    }
}

/// One question in a quiz session, with its options shuffled.
struct QuizItem: Identifiable, Hashable {
    let id: String
    let mcq: MCQ
    let cpgTitle: String
    let cpgEdition: String
    let options: [String]
    let correctIndex: Int

    init(mcq: MCQ, cpg: CPG) {
        id = mcq.id
        self.mcq = mcq
        cpgTitle = cpg.title
        cpgEdition = cpg.editionLabel
        let order = Array(mcq.options.indices).shuffled()
        options = order.map { mcq.options[$0] }
        correctIndex = order.firstIndex(of: mcq.answer) ?? 0
    }
}
