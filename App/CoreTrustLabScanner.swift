import SwiftUI
import UIKit
import Darwin

@main
struct CoreTrustLabScannerApp: App {
    var body: some Scene {
        WindowGroup { ContentView() }
    }
}

struct ContentView: View {
    @State private var report = DiagnosticReport.make()
    @State private var showingShare = false

    var body: some View {
        NavigationStack {
            List {
                Section("Thiết bị") {
                    row("Model", report.model)
                    row("Product type", report.productType)
                    row("iOS", report.osVersion)
                    row("Build", report.osBuild)
                    row("Kiến trúc", report.architecture)
                }
                Section("Phạm vi kiểm tra") {
                    Label("Thu thập thông tin thiết bị", systemImage: "checkmark.circle")
                    Label("Thông tin bundle của ứng dụng", systemImage: "checkmark.circle")
                    Label("Không đọc CoreTrust hệ thống", systemImage: "info.circle")
                    Label("Không kiểm thử bypass chữ ký", systemImage: "info.circle")
                }
                Section {
                    Button {
                        report = DiagnosticReport.make()
                    } label: {
                        Label("Quét lại thông tin", systemImage: "arrow.clockwise")
                    }
                    Button {
                        showingShare = true
                    } label: {
                        Label("Xuất báo cáo JSON", systemImage: "square.and.arrow.up")
                    }
                }
                Section("Lưu ý") {
                    Text("Ứng dụng này chỉ thu thập thông tin công khai mà app sandbox được phép truy cập. Nó không thể xác nhận có hay không có lỗ hổng CoreTrust.")
                        .font(.footnote)
                        .foregroundStyle(.secondary)
                }
            }
            .navigationTitle("CoreTrust Lab")
            .sheet(isPresented: $showingShare) {
                ShareSheet(items: [report.json])
            }
        }
    }

    private func row(_ title: String, _ value: String) -> some View {
        HStack {
            Text(title)
            Spacer()
            Text(value).foregroundStyle(.secondary).multilineTextAlignment(.trailing)
        }
    }
}

struct DiagnosticReport: Codable {
    let model: String
    let productType: String
    let osVersion: String
    let osBuild: String
    let architecture: String
    let appIdentifier: String
    let appVersion: String
    let timestampUTC: String

    var json: String {
        let encoder = JSONEncoder()
        encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
        guard let data = try? encoder.encode(self),
              let text = String(data: data, encoding: .utf8) else { return "{}" }
        return text
    }

    static func make() -> DiagnosticReport {
        var system = utsname()
        uname(&system)
        let machine = withUnsafePointer(to: &system.machine) {
            $0.withMemoryRebound(to: CChar.self, capacity: MemoryLayout.size(ofValue: system.machine)) {
                String(cString: $0)
            }
        }
        let info = Bundle.main.infoDictionary ?? [:]
        return DiagnosticReport(
            model: UIDevice.current.model,
            productType: machine,
            osVersion: UIDevice.current.systemVersion,
            osBuild: "Not exposed to ordinary iOS apps",
            architecture: machine,
            appIdentifier: Bundle.main.bundleIdentifier ?? "unknown",
            appVersion: info["CFBundleShortVersionString"] as? String ?? "1.0",
            timestampUTC: ISO8601DateFormatter().string(from: Date())
        )
    }
}

struct ShareSheet: UIViewControllerRepresentable {
    let items: [Any]
    func makeUIViewController(context: Context) -> UIActivityViewController {
        UIActivityViewController(activityItems: items, applicationActivities: nil)
    }
    func updateUIViewController(_ controller: UIActivityViewController, context: Context) {}
}
