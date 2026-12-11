import SwiftUI

@main
struct MYCPGStudyApp: App {
    @State private var store = Store()

    var body: some Scene {
        WindowGroup {
            ContentView()
                .environment(store)
        }
    }
}

struct ContentView: View {
    var body: some View {
        TabView {
            LibraryView()
                .tabItem { Label("Guidelines", systemImage: "books.vertical.fill") }
            QuizHomeView()
                .tabItem { Label("Quiz", systemImage: "checklist") }
            SavedView()
                .tabItem { Label("Saved", systemImage: "bookmark.fill") }
            AboutView()
                .tabItem { Label("About", systemImage: "info.circle") }
        }
    }
}
