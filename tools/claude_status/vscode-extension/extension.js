// Claude Status: in VS Code's status bar -
//   Claude 14% - 3h 12m left  |  Task 40%: check.py: tests (1/13)
// The usage part runs tools/claude_status/usage_status.py --json (an estimate from ccusage) every few minutes;
// the task part watches tools/local/task_status.json (git ignored), written by check.py and
// tools/claude_status/task_status.py.
// Yellow from 75% used, red from 90% (CLAUDE.md Rule 9). Click: refresh the usage now.
// Beside it a Dev Admin button: starts tools/debugger/admin.py, one copy only.
const vscode = require('vscode');
const cp = require('child_process');
const fs = require('fs');
const path = require('path');

function activate(context) {
  const folder = (vscode.workspace.workspaceFolders || []).map(f => f.uri.fsPath)
    .find(p => fs.existsSync(path.join(p, 'tools', 'claude_status', 'usage_status.py')));
  if (!folder) {
    return;
  }
  const scripts = path.join(folder, 'tools', 'claude_status');
  const local = path.join(folder, 'tools', 'local');
  fs.mkdirSync(local, { recursive: true });            // git ignored - check.py writes its progress here once it exists
  const statusFile = path.join(local, 'task_status.json');
  const item = vscode.window.createStatusBarItem('claudeStatus.usage', vscode.StatusBarAlignment.Left, 100);
  item.name = 'Claude Status';
  item.command = 'claudeStatus.refresh';
  item.show();
  context.subscriptions.push(item);

  let usage = 'Claude ...';
  let usageTip = 'Reading the usage estimate...';
  let percent = null;
  let task = '';
  let taskTip = '';
  let busy = false;

  function render() {
    item.text = `$(sparkle) ${usage}` + (task ? `  |  ${task}` : '');
    item.tooltip = `${usageTip}\n\n${taskTip || 'No task running'}\n\nClick to refresh the usage now.`;
    item.backgroundColor = percent === null ? undefined
      : percent >= 90 ? new vscode.ThemeColor('statusBarItem.errorBackground')
      : percent >= 75 ? new vscode.ThemeColor('statusBarItem.warningBackground') : undefined;
  }

  function refreshUsage() {
    if (busy) {
      return;
    }
    busy = true;
    const python = vscode.workspace.getConfiguration('claudeStatus').get('python', 'python');
    cp.execFile(python, [path.join(scripts, 'usage_status.py'), '--json'], { cwd: folder, timeout: 180000, windowsHide: true },
      (error, stdout) => {
        busy = false;
        try {
          if (error) {
            throw error;
          }
          const data = JSON.parse(stdout.trim().split(/\r?\n/).pop());
          percent = data.percent;
          usage = percent === null ? 'Claude ?' : `Claude ${Math.round(percent)}%` + (data.leftTime ? ` \u00b7 ${data.leftTime} left` : '');
          const millions = n => (n / 1000000).toFixed(1) + ' million';
          usageTip = data.limit
            ? `Estimate Used: ${millions(data.used)} tokens, ${percent}% of the estimated limit (${millions(data.limit)}).\n` +
              `Estimate Left: ${millions(Math.max(0, data.limit - data.used))} tokens, with ${data.leftTime} to go.\n` +
              'An estimate from ccusage - the Account & Usage button shows the plan\'s own figure.'
            : 'No active 5-hour block yet.';
        } catch (e) {
          usage = 'Claude ?';
          usageTip = `The usage estimate failed: ${e.message || e}`;
        }
        render();
      });
  }

  function readTask() {
    let data = null;
    try {
      data = JSON.parse(fs.readFileSync(statusFile, 'utf8'));
    } catch (e) {
      data = null;
    }
    if (!data || data.state === 'idle' || !data.text) {
      task = '';
      taskTip = '';
    } else {
      const minutes = Math.round((Date.now() / 1000 - data.time) / 60);
      const count = data.total ? ` (${data.done}/${data.total})` : '';
      const share = data.percent !== null && data.percent !== undefined ? ` ${data.percent}%` : '';
      if (data.state === 'done') {
        task = `$(check) Task done: ${data.text}`;
      } else if (data.state === 'failed') {
        task = `$(error) Task failed: ${data.text}`;
      } else {
        const stale = minutes >= 60 ? ' (no news for an hour)' : '';
        task = `$(sync~spin) Task${share}: ${data.text}${stale}`;
      }
      taskTip = `Task: ${data.text}${count} - ${data.state}, updated ${minutes} min ago`;
    }
    render();
  }

  // The Dev Admin button, just right of the Claude item (user, 2026-12-30): one click starts
  // tools/debugger/admin.py; admin.py itself refuses a second copy (exit code 3), so a click while it is open
  // only says so. [OS] the window - windows / macos / linux: pywebview's own, else the browser (admin.py decides)
  const admin = vscode.window.createStatusBarItem('claudeStatus.devAdmin', vscode.StatusBarAlignment.Left, 99);
  admin.name = 'Fusion Dev Admin';
  admin.text = '$(dashboard) Dev Admin';
  admin.tooltip = 'Open the Fusion Dev Admin (tools/debugger/admin.py) - only one copy runs';
  admin.command = 'claudeStatus.devAdmin';
  admin.show();
  context.subscriptions.push(admin);
  let starting = false;
  context.subscriptions.push(vscode.commands.registerCommand('claudeStatus.devAdmin', () => {
    if (starting) {
      return;                                            // a second click while it starts
    }
    starting = true;
    admin.text = '$(sync~spin) Dev Admin';
    // [OS] how it starts - windows: pythonw (the same Python, no console window) and nothing hidden - windowsHide
    // would hide the Dev Admin's own window too (Windows applies it to the first window shown); linux / macos / other:
    // python as set, no console opens
    let python = vscode.workspace.getConfiguration('claudeStatus').get('python', 'python');
    if (process.platform === 'win32') {
      const windowed = python.replace(/python(\.exe)?$/i, 'pythonw$1');
      python = windowed !== python && (!path.isAbsolute(windowed) || fs.existsSync(windowed)) ? windowed : python;
    }
    const child = cp.spawn(python, [path.join(folder, 'tools', 'debugger', 'admin.py')],
      { cwd: folder, detached: true, windowsHide: false, stdio: 'ignore' });
    const done = () => { starting = false; admin.text = '$(dashboard) Dev Admin'; };
    const timer = setTimeout(done, 5000);                // still running after 5 s - it opened
    child.on('error', e => {
      clearTimeout(timer);
      done();
      vscode.window.showErrorMessage(`The Dev Admin could not start: ${e.message}`);
    });
    child.on('exit', code => {
      clearTimeout(timer);
      done();
      if (code === 3) {
        vscode.window.showInformationMessage('The Dev Admin is open already - look for its window in the taskbar.');
      } else if (code) {
        vscode.window.showErrorMessage(`The Dev Admin stopped (exit code ${code}) - run python tools/debugger/admin.py to see why.`);
      }
    });
  }));

  context.subscriptions.push(vscode.commands.registerCommand('claudeStatus.refresh', () => {
    usage = 'Claude ...';
    render();
    refreshUsage();
  }));
  fs.watchFile(statusFile, { interval: 1000 }, readTask);
  context.subscriptions.push({ dispose: () => fs.unwatchFile(statusFile) });
  const minutes = vscode.workspace.getConfiguration('claudeStatus').get('refreshMinutes', 5);
  const timer = setInterval(refreshUsage, Math.max(1, minutes) * 60000);
  context.subscriptions.push({ dispose: () => clearInterval(timer) });
  readTask();
  refreshUsage();
}

function deactivate() {}

module.exports = { activate, deactivate };
