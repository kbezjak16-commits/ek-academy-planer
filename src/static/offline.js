// Offline functionality utilities
class OfflineManager {
    constructor() {
        this.dbName = 'EKAcademyOffline';
        this.dbVersion = 1;
        this.isOnline = navigator.onLine;
        this.pendingRequests = [];
        
        this.init();
    }
    
    async init() {
        // Register service worker
        if ('serviceWorker' in navigator) {
            try {
                await navigator.serviceWorker.register('/sw.js');
                console.log('Service Worker registered');
            } catch (error) {
                console.log('Service Worker registration failed:', error);
            }
        }
        
        // Listen for online/offline events
        window.addEventListener('online', () => {
            this.isOnline = true;
            this.syncPendingRequests();
            this.showOnlineStatus();
        });
        
        window.addEventListener('offline', () => {
            this.isOnline = false;
            this.showOfflineStatus();
        });
        
        // Initialize IndexedDB
        await this.initDB();
        
        // Show initial status
        if (!this.isOnline) {
            this.showOfflineStatus();
        }
    }
    
    initDB() {
        return new Promise((resolve, reject) => {
            const request = indexedDB.open(this.dbName, this.dbVersion);
            
            request.onerror = () => reject(request.error);
            request.onsuccess = () => resolve(request.result);
            
            request.onupgradeneeded = (event) => {
                const db = event.target.result;
                
                // Create object stores
                if (!db.objectStoreNames.contains('offlineData')) {
                    db.createObjectStore('offlineData', { keyPath: 'id', autoIncrement: true });
                }
                
                if (!db.objectStoreNames.contains('assignments')) {
                    db.createObjectStore('assignments', { keyPath: 'id' });
                }
                
                if (!db.objectStoreNames.contains('checkins')) {
                    db.createObjectStore('checkins', { keyPath: 'id', autoIncrement: true });
                }
                
                if (!db.objectStoreNames.contains('photos')) {
                    db.createObjectStore('photos', { keyPath: 'id', autoIncrement: true });
                }
            };
        });
    }
    
    async storeOfflineRequest(url, method, data) {
        try {
            const db = await this.initDB();
            const transaction = db.transaction(['offlineData'], 'readwrite');
            const store = transaction.objectStore('offlineData');
            
            const request = {
                url: url,
                method: method,
                body: JSON.stringify(data),
                headers: { 'Content-Type': 'application/json' },
                timestamp: new Date().toISOString()
            };
            
            await store.add(request);
            console.log('Request stored for offline sync:', request);
            
            this.showOfflineMessage('Daten werden synchronisiert, sobald Sie wieder online sind.');
            
        } catch (error) {
            console.error('Failed to store offline request:', error);
        }
    }
    
    async syncPendingRequests() {
        try {
            const db = await this.initDB();
            const transaction = db.transaction(['offlineData'], 'readwrite');
            const store = transaction.objectStore('offlineData');
            const getAllRequest = store.getAll();
            
            getAllRequest.onsuccess = async () => {
                const requests = getAllRequest.result;
                
                for (const request of requests) {
                    try {
                        const response = await fetch(request.url, {
                            method: request.method,
                            headers: request.headers,
                            body: request.body
                        });
                        
                        if (response.ok) {
                            // Remove from offline storage
                            await store.delete(request.id);
                            console.log('Synced offline request:', request.id);
                        }
                    } catch (error) {
                        console.log('Failed to sync request:', request.id, error);
                    }
                }
                
                if (requests.length > 0) {
                    this.showOnlineMessage(`${requests.length} Änderungen wurden synchronisiert.`);
                }
            };
            
        } catch (error) {
            console.error('Failed to sync pending requests:', error);
        }
    }
    
    async storeAssignmentOffline(assignment) {
        try {
            const db = await this.initDB();
            const transaction = db.transaction(['assignments'], 'readwrite');
            const store = transaction.objectStore('assignments');
            
            await store.put(assignment);
            console.log('Assignment stored offline:', assignment.id);
            
        } catch (error) {
            console.error('Failed to store assignment offline:', error);
        }
    }
    
    async getOfflineAssignments() {
        try {
            const db = await this.initDB();
            const transaction = db.transaction(['assignments'], 'readonly');
            const store = transaction.objectStore('assignments');
            const getAllRequest = store.getAll();
            
            return new Promise((resolve, reject) => {
                getAllRequest.onsuccess = () => resolve(getAllRequest.result);
                getAllRequest.onerror = () => reject(getAllRequest.error);
            });
            
        } catch (error) {
            console.error('Failed to get offline assignments:', error);
            return [];
        }
    }
    
    async storeCheckinOffline(checkinData) {
        try {
            const db = await this.initDB();
            const transaction = db.transaction(['checkins'], 'readwrite');
            const store = transaction.objectStore('checkins');
            
            checkinData.offline = true;
            checkinData.timestamp = new Date().toISOString();
            
            await store.add(checkinData);
            console.log('Check-in stored offline:', checkinData);
            
            this.showOfflineMessage('Check-in gespeichert. Wird synchronisiert, sobald Sie online sind.');
            
        } catch (error) {
            console.error('Failed to store check-in offline:', error);
        }
    }
    
    async storePhotoOffline(photoData, file) {
        try {
            const db = await this.initDB();
            const transaction = db.transaction(['photos'], 'readwrite');
            const store = transaction.objectStore('photos');
            
            // Convert file to base64 for offline storage
            const base64 = await this.fileToBase64(file);
            
            const offlinePhoto = {
                ...photoData,
                fileData: base64,
                offline: true,
                timestamp: new Date().toISOString()
            };
            
            await store.add(offlinePhoto);
            console.log('Photo stored offline:', offlinePhoto);
            
            this.showOfflineMessage('Foto gespeichert. Wird hochgeladen, sobald Sie online sind.');
            
        } catch (error) {
            console.error('Failed to store photo offline:', error);
        }
    }
    
    fileToBase64(file) {
        return new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.readAsDataURL(file);
            reader.onload = () => resolve(reader.result);
            reader.onerror = error => reject(error);
        });
    }
    
    showOfflineStatus() {
        this.showStatusMessage('📱 Offline-Modus aktiv', 'warning');
    }
    
    showOnlineStatus() {
        this.showStatusMessage('🌐 Wieder online', 'success');
        setTimeout(() => this.hideStatusMessage(), 3000);
    }
    
    showOfflineMessage(message) {
        this.showStatusMessage(`📱 ${message}`, 'info');
        setTimeout(() => this.hideStatusMessage(), 5000);
    }
    
    showOnlineMessage(message) {
        this.showStatusMessage(`✅ ${message}`, 'success');
        setTimeout(() => this.hideStatusMessage(), 3000);
    }
    
    showStatusMessage(message, type) {
        // Remove existing status message
        const existing = document.getElementById('offline-status');
        if (existing) {
            existing.remove();
        }
        
        // Create new status message
        const statusDiv = document.createElement('div');
        statusDiv.id = 'offline-status';
        statusDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 12px 20px;
            border-radius: 8px;
            color: white;
            font-weight: 600;
            z-index: 10000;
            font-size: 14px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            transition: all 0.3s ease;
        `;
        
        // Set background color based on type
        switch (type) {
            case 'warning':
                statusDiv.style.backgroundColor = '#f59e0b';
                break;
            case 'success':
                statusDiv.style.backgroundColor = '#10b981';
                break;
            case 'info':
                statusDiv.style.backgroundColor = '#3b82f6';
                break;
            default:
                statusDiv.style.backgroundColor = '#6b7280';
        }
        
        statusDiv.textContent = message;
        document.body.appendChild(statusDiv);
        
        // Animate in
        setTimeout(() => {
            statusDiv.style.transform = 'translateX(0)';
            statusDiv.style.opacity = '1';
        }, 100);
    }
    
    hideStatusMessage() {
        const statusDiv = document.getElementById('offline-status');
        if (statusDiv) {
            statusDiv.style.transform = 'translateX(100%)';
            statusDiv.style.opacity = '0';
            setTimeout(() => statusDiv.remove(), 300);
        }
    }
    
    // Enhanced API call function with offline support
    async apiCallWithOffline(endpoint, options = {}) {
        if (this.isOnline) {
            try {
                const response = await fetch(endpoint, {
                    headers: {
                        'Content-Type': 'application/json',
                        ...options.headers
                    },
                    ...options
                });
                
                if (!response.ok) {
                    const errorData = await response.json().catch(() => ({}));
                    throw new Error(errorData.error || `HTTP ${response.status}`);
                }
                
                return await response.json();
            } catch (error) {
                // If online but request failed, store for later
                if (options.method && options.method !== 'GET') {
                    await this.storeOfflineRequest(endpoint, options.method, JSON.parse(options.body || '{}'));
                }
                throw error;
            }
        } else {
            // Offline mode
            if (options.method && options.method !== 'GET') {
                await this.storeOfflineRequest(endpoint, options.method, JSON.parse(options.body || '{}'));
                return { message: 'Gespeichert für Offline-Synchronisation' };
            } else {
                // For GET requests, try to return cached data
                if (endpoint.includes('/assignments')) {
                    return await this.getOfflineAssignments();
                }
                throw new Error('Keine Internetverbindung verfügbar');
            }
        }
    }
}

// Initialize offline manager
const offlineManager = new OfflineManager();

// Export for use in main app
window.offlineManager = offlineManager;
