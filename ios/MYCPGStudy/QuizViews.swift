import SwiftUI

struct QuizHomeView: View {
    @Environment(Store.self) private var store
    @State private var length = 10
    @State private var showResetConfirm = false

    private let lengths = [10, 20, 50, 0] // 0 = all

    var body: some View {
        NavigationStack {
            List {
                Section("Your progress") {
                    let answered = store.answeredCount
                    let total = store.allQuestionCount
                    ProgressView(value: Double(answered), total: Double(max(total, 1))) {
                        Text("\(answered) of \(total) questions attempted")
                    }
                    if answered > 0 {
                        LabeledContent("Correct on last attempt",
                                       value: "\(store.correctCount) (\(Int(Double(store.correctCount) / Double(answered) * 100))%)")
                    }
                }

                Section("Questions per session") {
                    Picker("Length", selection: $length) {
                        ForEach(lengths, id: \.self) { n in
                            Text(n == 0 ? "All" : "\(n)").tag(n)
                        }
                    }
                    .pickerStyle(.segmented)
                }

                Section("Start a quiz") {
                    quizLink("Mixed: all specialties", icon: "shuffle", scope: .all)
                    quizLink("Questions I haven't tried", icon: "sparkles", scope: .unanswered)
                    quizLink("Review my mistakes (\(store.missedIDs.count))", icon: "arrow.uturn.backward.circle", scope: .missed)
                }

                Section("By specialty") {
                    ForEach(store.library.specialties) { spec in
                        let n = store.cpgs(in: spec).reduce(0) { $0 + $1.mcqs.count }
                        if n > 0 {
                            quizLink("\(spec.name) (\(n))", icon: spec.icon, scope: .specialty(spec.id))
                        }
                    }
                }

                if store.answeredCount > 0 {
                    Section {
                        Button("Reset quiz progress", role: .destructive) { showResetConfirm = true }
                    }
                }
            }
            .navigationTitle("MCQ Practice")
            .confirmationDialog("Reset all quiz progress?", isPresented: $showResetConfirm, titleVisibility: .visible) {
                Button("Reset", role: .destructive) { store.resetProgress() }
            }
        }
    }

    private func quizLink(_ title: String, icon: String, scope: QuizScope) -> some View {
        NavigationLink {
            QuizView(items: store.makeQuiz(scope: scope, limit: length == 0 ? nil : length), title: title)
        } label: {
            Label(title, systemImage: icon)
        }
    }
}

struct QuizView: View {
    @Environment(Store.self) private var store
    @Environment(\.dismiss) private var dismiss

    let title: String
    @State private var items: [QuizItem]
    @State private var index = 0
    @State private var selected: Int?
    @State private var score = 0
    @State private var answers: [String: Int] = [:]
    @State private var finished = false

    init(items: [QuizItem], title: String) {
        _items = State(initialValue: items)
        self.title = title
    }

    var body: some View {
        Group {
            if items.isEmpty {
                ContentUnavailableView("No questions here",
                                       systemImage: "checkmark.circle",
                                       description: Text("Try another set of questions."))
            } else if finished {
                QuizResultView(items: items, answers: answers, score: score) {
                    restart()
                } onDone: {
                    dismiss()
                }
            } else {
                questionView(items[index])
            }
        }
        .navigationTitle(title)
        .navigationBarTitleDisplayMode(.inline)
    }

    @ViewBuilder
    private func questionView(_ item: QuizItem) -> some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                HStack {
                    Text("Question \(index + 1) of \(items.count)")
                    Spacer()
                    Text("Score \(score)")
                }
                .font(.subheadline.weight(.semibold))
                .foregroundStyle(.secondary)

                ProgressView(value: Double(index), total: Double(items.count))

                Text(item.mcq.stem)
                    .font(.title3.weight(.semibold))
                    .fixedSize(horizontal: false, vertical: true)

                ForEach(Array(item.options.enumerated()), id: \.offset) { i, option in
                    OptionButton(letter: String(UnicodeScalar(65 + i)!),
                                 text: option,
                                 state: optionState(i, item: item)) {
                        choose(i, item: item)
                    }
                }

                if let selected {
                    let correct = selected == item.correctIndex
                    VStack(alignment: .leading, spacing: 8) {
                        Label(correct ? "Correct" : "Incorrect",
                              systemImage: correct ? "checkmark.circle.fill" : "xmark.circle.fill")
                            .font(.headline)
                            .foregroundStyle(correct ? .green : .red)
                        Text(item.mcq.explanation)
                            .fixedSize(horizontal: false, vertical: true)
                        Text("Source: \(item.cpgTitle) (\(item.cpgEdition))")
                            .font(.footnote)
                            .foregroundStyle(.secondary)
                    }
                    .padding()
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .background(.thinMaterial, in: RoundedRectangle(cornerRadius: 12))

                    Button {
                        next()
                    } label: {
                        Text(index + 1 < items.count ? "Next question" : "See results")
                            .frame(maxWidth: .infinity)
                    }
                    .buttonStyle(.borderedProminent)
                    .controlSize(.large)
                }
            }
            .padding()
        }
    }

    private func optionState(_ i: Int, item: QuizItem) -> OptionButton.Status {
        guard let selected else { return .idle }
        if i == item.correctIndex { return .correct }
        if i == selected { return .wrong }
        return .dimmed
    }

    private func choose(_ i: Int, item: QuizItem) {
        guard selected == nil else { return }
        selected = i
        answers[item.id] = i
        let correct = i == item.correctIndex
        if correct { score += 1 }
        store.record(item.mcq.id, correct: correct)
        UIImpactFeedbackGenerator(style: correct ? .light : .rigid).impactOccurred()
    }

    private func next() {
        selected = nil
        if index + 1 < items.count {
            index += 1
        } else {
            finished = true
        }
    }

    private func restart() {
        items = items.map { QuizItem(mcq: $0.mcq, cpg: store.cpg(forQuestion: $0.mcq.id)!) }.shuffled()
        index = 0
        score = 0
        answers = [:]
        selected = nil
        finished = false
    }
}

struct OptionButton: View {
    enum Status { case idle, correct, wrong, dimmed }

    let letter: String
    let text: String
    let state: Status
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack(alignment: .top, spacing: 12) {
                Text(letter)
                    .font(.headline)
                    .frame(width: 28, height: 28)
                    .background(badgeColor.opacity(0.2), in: Circle())
                Text(text)
                    .multilineTextAlignment(.leading)
                    .fixedSize(horizontal: false, vertical: true)
                Spacer(minLength: 0)
                if state == .correct { Image(systemName: "checkmark.circle.fill").foregroundStyle(.green) }
                if state == .wrong { Image(systemName: "xmark.circle.fill").foregroundStyle(.red) }
            }
            .padding(12)
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(background, in: RoundedRectangle(cornerRadius: 12))
            .overlay(RoundedRectangle(cornerRadius: 12).stroke(border, lineWidth: 1.5))
            .opacity(state == .dimmed ? 0.55 : 1)
        }
        .buttonStyle(.plain)
        .disabled(state != .idle)
    }

    private var badgeColor: Color {
        switch state {
        case .correct: .green
        case .wrong: .red
        default: .accentColor
        }
    }
    private var background: Color {
        switch state {
        case .correct: .green.opacity(0.12)
        case .wrong: .red.opacity(0.12)
        default: Color(.secondarySystemGroupedBackground)
        }
    }
    private var border: Color {
        switch state {
        case .correct: .green
        case .wrong: .red
        default: Color(.separator)
        }
    }
}

struct QuizResultView: View {
    let items: [QuizItem]
    let answers: [String: Int]
    let score: Int
    let onRestart: () -> Void
    let onDone: () -> Void

    var body: some View {
        List {
            Section {
                VStack(spacing: 8) {
                    Text("\(score) / \(items.count)")
                        .font(.system(size: 48, weight: .bold, design: .rounded))
                    Text("\(Int(Double(score) / Double(max(items.count, 1)) * 100))% correct")
                        .foregroundStyle(.secondary)
                }
                .frame(maxWidth: .infinity)
                .padding(.vertical)
                Button("Try these again", action: onRestart)
                Button("Done", action: onDone)
            }
            Section("Review") {
                ForEach(items) { item in
                    let chosen = answers[item.id]
                    let right = chosen == item.correctIndex
                    DisclosureGroup {
                        VStack(alignment: .leading, spacing: 6) {
                            if let chosen, !right {
                                Text("Your answer: \(item.options[chosen])").foregroundStyle(.red)
                            }
                            Text("Answer: \(item.options[item.correctIndex])").foregroundStyle(.green)
                            Text(item.mcq.explanation)
                            Text("\(item.cpgTitle) (\(item.cpgEdition))").font(.footnote).foregroundStyle(.secondary)
                        }
                        .padding(.vertical, 4)
                    } label: {
                        HStack(alignment: .top) {
                            Image(systemName: right ? "checkmark.circle.fill" : "xmark.circle.fill")
                                .foregroundStyle(right ? .green : .red)
                            Text(item.mcq.stem).lineLimit(3)
                        }
                    }
                }
            }
        }
    }
}
