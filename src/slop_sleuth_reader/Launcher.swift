import AppKit
import UniformTypeIdentifiers

// One document per launch. Closing this window ends the child watcher.
final class Launcher: NSObject, NSApplicationDelegate, NSWindowDelegate {
    private var started = false
    private let child = Process()
    private let output = Pipe()
    private var window: NSWindow?

    func application(_ app: NSApplication, open urls: [URL]) {
        guard !started else {
            window?.makeKeyAndOrderFront(nil)
            return
        }
        guard urls.count == 1, let url = urls.first, url.isFileURL else {
            fail("Drop one .md or .txt file at a time.")
            return
        }
        watch(url)
    }

    func applicationDidFinishLaunching(_ note: Notification) {
        guard !started else { return }
        let panel = NSOpenPanel()
        panel.allowedContentTypes = ["md","txt"].compactMap { UTType(filenameExtension:$0) }
        panel.allowsMultipleSelection = false
        panel.canChooseDirectories = false
        panel.prompt = "Watch"
        NSApp.activate(ignoringOtherApps:true)
        guard panel.runModal() == .OK, let url = panel.url else {
            NSApp.terminate(nil)
            return
        }
        watch(url)
    }

    private func fail(_ message: String) {
        started = true
        let alert = NSAlert()
        alert.messageText = "Slop Sleuth stopped"
        alert.informativeText = message
        alert.runModal()
        NSApp.terminate(nil)
    }

    private func watch(_ url: URL) {
        started = true
        guard let python = Bundle.main.infoDictionary?["Python"] as? String,
              let pandoc = Bundle.main.infoDictionary?["PandocDirectory"] as? String else {
            fail("Reinstall the launcher.")
            return
        }
        child.executableURL = URL(fileURLWithPath:python)
        child.arguments = ["-I","-m","slop_sleuth_reader.pair","--watch",
                           "--parent",String(getpid()),"--",url.path]
        child.environment = ["PATH":pandoc+":/usr/bin:/bin","HOME":NSHomeDirectory()]
        child.standardOutput = output
        child.standardError = FileHandle.nullDevice
        child.terminationHandler = { process in
            DispatchQueue.main.async {
                if process.terminationStatus != 0 {
                    self.fail("Check Marked, Pandoc and the Python installation. Choose a UTF-8 .md or .txt file you own, under 1 MiB, without links.")
                } else {
                    NSApp.terminate(nil)
                }
            }
        }
        do { try child.run() }
        catch { fail("Reinstall the launcher from a working Slop Sleuth installation."); return }

        let status = NSWindow(contentRect:NSRect(x:0,y:0,width:400,height:128),
                              styleMask:[.titled,.closable,.miniaturizable], backing:.buffered, defer:false)
        status.isReleasedWhenClosed = false
        status.delegate = self
        status.title = "Watching " + url.lastPathComponent
        let label = NSTextField(wrappingLabelWithString:"Opening Marked…")
        label.frame = NSRect(x:20,y:58,width:360,height:52)
        label.isSelectable = true
        status.contentView?.addSubview(label)
        let stop = NSButton(title:"Stop Watching", target:status, action:#selector(NSWindow.performClose(_:)))
        stop.frame = NSRect(x:116,y:15,width:168,height:34)
        status.contentView?.addSubview(stop)
        window = status
        status.center()
        status.makeKeyAndOrderFront(nil)
        output.fileHandleForReading.readabilityHandler = { handle in
            let data = handle.availableData
            if data.isEmpty { handle.readabilityHandler = nil; return }
            DispatchQueue.main.async {
                if let line = String(data:data,encoding:.utf8)?.split(separator:"\n").first,
                   line.count == 16 {
                    label.stringValue = "After stopping and closing both Marked windows, remove the copies in Terminal with\nslop-sleuth-pair --clean " + line
                }
            }
        }
    }

    func windowWillClose(_ notification: Notification) { NSApp.terminate(nil) }
    func applicationWillTerminate(_ notification: Notification) {
        child.terminationHandler = nil
        if child.isRunning { child.interrupt() }
    }
}

let app = NSApplication.shared
let launcher = Launcher()
app.delegate = launcher
app.setActivationPolicy(.regular)
let bar = NSMenu()
let item = bar.addItem(withTitle:"",action:nil,keyEquivalent:"")
item.submenu = NSMenu()
item.submenu?.addItem(withTitle:"Quit Slop Sleuth",action:#selector(NSApplication.terminate(_:)),keyEquivalent:"q")
app.mainMenu = bar
app.run()
