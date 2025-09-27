const { app, BrowserWindow, Menu } = require('electron');
const path = require('path');
const { spawn } = require('child_process');

let mainWindow;
let backendProcess;

function createWindow() {
  // Create the browser window
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1200,
    minHeight: 700,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js')
    },
    title: 'Taste Paradise - Restaurant Management',
    show: false,
    autoHideMenuBar: true
  });

  // Set window title explicitly after window is created
  mainWindow.setTitle('Taste Paradise - Restaurant Management');

  // Start backend server first
  startBackend();

  // Wait a moment for backend to start, then load frontend
  setTimeout(() => {
    mainWindow.loadFile(path.join(__dirname, 'build', 'index.html'));
  }, 3000);

  // Show window when ready and inject CSS to hide watermark
  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    
    // Hide the "Made with Emergent" watermark
    setTimeout(() => {
      mainWindow.webContents.executeJavaScript(`
        // Create style element to hide watermarks
        const style = document.createElement('style');
        style.textContent = \`
          [class*="emergent"], 
          [id*="emergent"],
          [data-testid*="emergent"],
          div[style*="position: fixed"][style*="bottom"],
          div[style*="position: absolute"][style*="bottom"],
          .watermark,
          .emergent-watermark,
          div[style*="bottom: 20px"][style*="right: 20px"],
          div[style*="bottom:20px"][style*="right:20px"] {
            display: none !important;
            visibility: hidden !important;
            opacity: 0 !important;
          }
          
          /* Hide any elements with emergent text */
          *:contains("Made with Emergent"),
          *:contains("made with emergent"),
          *:contains("Emergent") {
            display: none !important;
          }
        \`;
        document.head.appendChild(style);
        
        // Also remove any elements containing emergent text
        setTimeout(() => {
          const elements = document.querySelectorAll('*');
          elements.forEach(el => {
            if (el.textContent && el.textContent.toLowerCase().includes('made with emergent')) {
              el.style.display = 'none';
              el.remove();
            }
            if (el.textContent && el.textContent.toLowerCase().includes('emergent')) {
              el.style.display = 'none';
              el.remove();
            }
          });
        }, 1000);
        
        // Remove title bar emergent text
        document.title = 'Taste Paradise - Restaurant Management';
        
        console.log('Watermark removal applied');
      `).catch(err => console.log('CSS injection error:', err));
    }, 2000);
  });

  // Handle window closed
  mainWindow.on('closed', () => {
    mainWindow = null;
    stopBackend();
  });

  // Update window title periodically to override any dynamic changes
  setInterval(() => {
    if (mainWindow) {
      mainWindow.setTitle('Taste Paradise - Restaurant Management');
    }
  }, 5000);
}

function startBackend() {
  const backendPath = path.join(__dirname, 'backend-dist', 'server.exe');
  
  console.log('Starting backend from:', backendPath);
  
  if (require('fs').existsSync(backendPath)) {
    backendProcess = spawn(backendPath, [], {
      cwd: path.join(__dirname, 'backend-dist'),
      stdio: 'pipe',
      windowsHide: true // Hide console in production
    });

    backendProcess.on('error', (err) => {
      console.error('Backend process error:', err);
    });

    backendProcess.on('exit', (code) => {
      console.log('Backend process exited with code:', code);
      if (code !== 0) {
        // Try to restart backend once if it failed
        setTimeout(() => {
          if (!backendProcess) {
            startBackend();
          }
        }, 2000);
      }
    });

    // Log backend output
    if (backendProcess.stdout) {
      backendProcess.stdout.on('data', (data) => {
        console.log('Backend stdout:', data.toString());
      });
    }

    if (backendProcess.stderr) {
      backendProcess.stderr.on('data', (data) => {
        const output = data.toString();
        console.log('Backend stderr:', output);
        
        // Check for port conflict
        if (output.includes('error while attempting to bind') || output.includes('Address already in use')) {
          console.error('Port conflict detected! Backend failed to start.');
        }
      });
    }
  } else {
    console.error('Backend executable not found:', backendPath);
  }
}

function stopBackend() {
  if (backendProcess) {
    backendProcess.kill();
    backendProcess = null;
  }
}

// Create application menu
function createMenu() {
  const template = [
    {
      label: 'File',
      submenu: [
        {
          label: 'New Order',
          accelerator: 'CmdOrCtrl+N',
          click: () => {
            mainWindow.webContents.executeJavaScript("window.location.hash = '#/new-order'");
          }
        },
        { type: 'separator' },
        {
          label: 'Exit',
          accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
          click: () => {
            app.quit();
          }
        }
      ]
    },
    {
      label: 'View',
      submenu: [
        {
          label: 'Dashboard',
          accelerator: 'CmdOrCtrl+1',
          click: () => {
            mainWindow.webContents.executeJavaScript("window.location.hash = '#/dashboard'");
          }
        },
        {
          label: 'Orders',
          accelerator: 'CmdOrCtrl+2',
          click: () => {
            mainWindow.webContents.executeJavaScript("window.location.hash = '#/orders'");
          }
        },
        {
          label: 'Menu Management',
          accelerator: 'CmdOrCtrl+3',
          click: () => {
            mainWindow.webContents.executeJavaScript("window.location.hash = '#/menu'");
          }
        },
        { type: 'separator' },
        {
          label: 'Reload',
          accelerator: 'CmdOrCtrl+R',
          click: () => {
            mainWindow.webContents.reload();
          }
        }
      ]
    }
  ];

  const menu = Menu.buildFromTemplate(template);
  Menu.setApplicationMenu(menu);
}

// App event handlers
app.whenReady().then(() => {
  createWindow();
  createMenu();
});

app.on('window-all-closed', () => {
  stopBackend();
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('activate', () => {
  if (BrowserWindow.getAllWindows().length === 0) {
    createWindow();
  }
});

app.on('before-quit', () => {
  stopBackend();
});

// Prevent app from closing accidentally
app.on('window-all-closed', () => {
  stopBackend();
  app.quit();
});