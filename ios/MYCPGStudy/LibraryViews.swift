import SwiftUI

struct LibraryView: View {
    @Environment(Store.self) private var store
    @State private var query = ""
    @State private var coreOnly = false

    var body: some View {
        NavigationStack {
            List {
                if query.isEmpty {
                    Section {
                        Toggle("Summarised CPGs only", isOn: $coreOnly)
                    }
                    Section("Specialties") {
                        ForEach(store.library.specialties) { spec in
                            let items = store.cpgs(in: spec).filter { !coreOnly || $0.hasSummary }
                            if !items.isEmpty {
                                NavigationLink(value: spec) {
                                    SpecialtyRow(specialty: spec, count: items.count,
                                                 summarised: items.filter(\.hasSummary).count)
                                }
                            }
                        }
                    }
                } else {
                    let results = store.search(query)
                    if results.isEmpty {
                        ContentUnavailableView.search(text: query)
                    } else {
                        ForEach(results) { c in
                            NavigationLink(value: c) { CPGRow(cpg: c) }
                        }
                    }
                }
            }
            .navigationTitle("Malaysian CPGs")
            .searchable(text: $query, prompt: "Search titles and key points")
            .navigationDestination(for: Specialty.self) { spec in
                SpecialtyView(specialty: spec, coreOnly: coreOnly)
            }
            .navigationDestination(for: CPG.self) { c in
                CPGDetailView(cpg: c)
            }
        }
    }
}

struct SpecialtyRow: View {
    let specialty: Specialty
    let count: Int
    let summarised: Int

    var body: some View {
        HStack(spacing: 14) {
            Image(systemName: specialty.icon)
                .font(.title3)
                .foregroundStyle(.white)
                .frame(width: 38, height: 38)
                .background(Color.accentColor.gradient, in: RoundedRectangle(cornerRadius: 9))
            VStack(alignment: .leading, spacing: 2) {
                Text(specialty.name).font(.headline)
                Text("\(count) CPG\(count == 1 ? "" : "s") · \(summarised) summarised")
                    .font(.caption).foregroundStyle(.secondary)
            }
        }
        .padding(.vertical, 2)
    }
}

struct CPGRow: View {
    let cpg: CPG

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(cpg.title).font(.body.weight(.medium))
            HStack(spacing: 8) {
                Text(cpg.editionLabel)
                if cpg.hasSummary {
                    Label("Key points", systemImage: "text.badge.checkmark").labelStyle(.titleAndIcon)
                }
                if !cpg.mcqs.isEmpty {
                    Label("\(cpg.mcqs.count) MCQs", systemImage: "questionmark.circle")
                }
            }
            .font(.caption)
            .foregroundStyle(.secondary)
        }
        .padding(.vertical, 2)
    }
}

struct SpecialtyView: View {
    @Environment(Store.self) private var store
    let specialty: Specialty
    let coreOnly: Bool

    var body: some View {
        let items = store.cpgs(in: specialty).filter { !coreOnly || $0.hasSummary }
        let questions = items.reduce(0) { $0 + $1.mcqs.count }
        List {
            if questions > 0 {
                Section {
                    NavigationLink {
                        QuizView(items: store.makeQuiz(scope: .specialty(specialty.id), limit: nil),
                                 title: specialty.name)
                    } label: {
                        Label("Practise all \(questions) \(specialty.name) MCQs", systemImage: "play.circle.fill")
                    }
                }
            }
            Section {
                ForEach(items) { c in
                    NavigationLink(value: c) { CPGRow(cpg: c) }
                }
            }
        }
        .navigationTitle(specialty.name)
    }
}

struct CPGDetailView: View {
    @Environment(Store.self) private var store
    let cpg: CPG

    var body: some View {
        List {
            Section {
                VStack(alignment: .leading, spacing: 6) {
                    Text(cpg.title).font(.title3.bold())
                    Text(cpg.editionLabel).foregroundStyle(.secondary)
                    if let s = store.specialty(for: cpg) {
                        Label(s.name, systemImage: s.icon).font(.subheadline).foregroundStyle(.tint)
                    }
                }
                .padding(.vertical, 4)
                if let url = URL(string: cpg.sourceURL) {
                    Link(destination: url) {
                        Label("Open official CPG list (MaHTAS)", systemImage: "arrow.up.right.square")
                    }
                }
            }

            if !cpg.mcqs.isEmpty {
                Section {
                    NavigationLink {
                        QuizView(items: store.makeQuiz(scope: .cpg(cpg.id), limit: nil), title: cpg.title)
                    } label: {
                        Label("Practise \(cpg.mcqs.count) MCQs", systemImage: "play.circle.fill")
                            .font(.headline)
                    }
                }
            }

            if cpg.hasSummary {
                ForEach(cpg.sections, id: \.heading) { section in
                    Section(section.heading) {
                        ForEach(section.points, id: \.self) { point in
                            HStack(alignment: .firstTextBaseline, spacing: 10) {
                                Circle().fill(.tint).frame(width: 6, height: 6)
                                Text(point).textSelection(.enabled)
                            }
                        }
                    }
                }
                Section {
                    Text("Summary written for revision from the \(cpg.editionLabel) guideline. Always check the official CPG before using it in practice.")
                        .font(.footnote).foregroundStyle(.secondary)
                }
            } else {
                Section {
                    ContentUnavailableView("No summary yet",
                                           systemImage: "doc.text.magnifyingglass",
                                           description: Text("Open the official CPG list to read this guideline in full."))
                }
            }
        }
        .navigationTitle(cpg.title)
        .navigationBarTitleDisplayMode(.inline)
        .toolbar {
            ToolbarItem(placement: .topBarTrailing) {
                Button {
                    store.toggleBookmark(cpg)
                } label: {
                    Image(systemName: store.isBookmarked(cpg) ? "bookmark.fill" : "bookmark")
                }
                .accessibilityLabel(store.isBookmarked(cpg) ? "Remove bookmark" : "Bookmark")
            }
        }
    }
}

struct SavedView: View {
    @Environment(Store.self) private var store

    var body: some View {
        NavigationStack {
            let saved = store.library.cpgs.filter { store.bookmarks.contains($0.id) }
            List {
                if saved.isEmpty {
                    ContentUnavailableView("No saved CPGs",
                                           systemImage: "bookmark",
                                           description: Text("Tap the bookmark icon on any guideline to keep it here."))
                } else {
                    ForEach(saved) { c in
                        NavigationLink(value: c) { CPGRow(cpg: c) }
                    }
                }
            }
            .navigationTitle("Saved")
            .navigationDestination(for: CPG.self) { CPGDetailView(cpg: $0) }
        }
    }
}

struct AboutView: View {
    @Environment(Store.self) private var store

    var body: some View {
        NavigationStack {
            List {
                Section("Contents") {
                    LabeledContent("Guidelines listed", value: "\(store.library.cpgs.count)")
                    LabeledContent("With key-point summaries", value: "\(store.library.cpgs.filter(\.hasSummary).count)")
                    LabeledContent("MCQs", value: "\(store.allQuestionCount)")
                    LabeledContent("Content version", value: "\(store.library.version) (\(store.library.generated))")
                }
                Section("Important") {
                    Text("Summaries and MCQs were written as revision aids for family medicine exam preparation, based on the Malaysian Clinical Practice Guidelines published by MOH Malaysia, the Academy of Medicine of Malaysia and MaHTAS. They are not a substitute for the official guidelines. Check the latest edition before applying anything clinically.")
                    Text("Guideline texts are not copied into this app. Use the links to read the full official documents.")
                }
                Section("Official sources") {
                    Link("MaHTAS CPG list", destination: URL(string: "https://mymahtas.moh.gov.my/index.php/docman-list/publications/cpg-list")!)
                    Link("MOH Malaysia CPG page", destination: URL(string: "https://www.moh.gov.my/index.php/pages/view/3962")!)
                    Link("Academy of Medicine of Malaysia", destination: URL(string: "https://www.acadmed.org.my")!)
                }
            }
            .navigationTitle("About")
        }
    }
}
