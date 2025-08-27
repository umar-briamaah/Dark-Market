// sms_hook.js - Ultra-performance-optimized Frida script for intercepting iOS SMS/OTP messages

console.log("[Frida Hook] Starting ultra-performance SMS interception...");

// ===== PERFORMANCE OPTIMIZATION VARIABLES =====
const OTP_REGEX = /\b\d{6}\b/g;  // Global flag for multiple matches
const SMS_CACHE = new Map();  // Cache for duplicate SMS detection
const MAX_CACHE_SIZE = 100;   // Prevent memory bloat
const PERFORMANCE_THRESHOLDS = {
    HIGH_LOAD: 50,      // High load threshold (SMS/sec)
    MEDIUM_LOAD: 20,    // Medium load threshold
    LOW_LOAD: 5         // Low load threshold
};

// ===== ENHANCED PERFORMANCE MONITORING =====
let startTime = Date.now();
let smsCount = 0;
let otpCount = 0;
let errorCount = 0;
let performanceMetrics = {
    totalProcessingTime: 0,
    averageProcessingTime: 0,
    peakSMSRate: 0,
    peakOTPRate: 0,
    cacheHitRate: 0,
    cacheMissRate: 0
};

// ===== ADAPTIVE PERFORMANCE VARIABLES =====
let currentLoadLevel = 'LOW';
let adaptiveCacheSize = MAX_CACHE_SIZE;
let adaptiveDeduplicationTime = 5000; // 5 seconds base
let adaptiveCleanupInterval = 30000;  // 30 seconds base

// ===== PERFORMANCE PROFILING =====
let processingTimes = [];
let smsRates = [];
let otpRates = [];

// ===== ENHANCED SMS PROCESSING FUNCTION =====
function processSMS(smsBody, timestamp) {
    const processingStart = Date.now();
    
    // Adaptive deduplication based on load
    const smsHash = smsBody.length + '_' + smsBody.slice(0, 20);
    if (SMS_CACHE.has(smsHash)) {
        const lastSeen = SMS_CACHE.get(smsHash);
        if (timestamp - lastSeen < adaptiveDeduplicationTime) {
            performanceMetrics.cacheHitRate++;
            return null;
        }
    }
    
    performanceMetrics.cacheMissRate++;
    
    // Adaptive cache management
    if (SMS_CACHE.size >= adaptiveCacheSize) {
        // LRU with adaptive cleanup
        const entries = Array.from(SMS_CACHE.entries());
        const sortedEntries = entries.sort((a, b) => a[1] - b[1]);
        const entriesToRemove = Math.floor(adaptiveCacheSize * 0.2); // Remove 20%
        
        for (let i = 0; i < entriesToRemove; i++) {
            SMS_CACHE.delete(sortedEntries[i][0]);
        }
    }
    
    SMS_CACHE.set(smsHash, timestamp);
    
    // Enhanced OTP extraction with multiple patterns
    const otpMatches = [];
    let match;
    
    // Reset regex state and find all matches
    OTP_REGEX.lastIndex = 0;
    while ((match = OTP_REGEX.exec(smsBody)) !== null) {
        otpMatches.push(match[0]);
    }
    
    // Performance tracking
    const processingTime = Date.now() - processingStart;
    processingTimes.push(processingTime);
    
    // Keep only last 100 processing times for rolling average
    if (processingTimes.length > 100) {
        processingTimes.shift();
    }
    
    return otpMatches;
}

// ===== LOAD-ADAPTIVE PERFORMANCE MANAGEMENT =====
function updateLoadLevel() {
    const elapsed = Date.now() - startTime;
    const currentSMSRate = smsCount / (elapsed / 1000);
    const currentOTPRate = otpCount / (elapsed / 1000);
    
    // Update peak rates
    performanceMetrics.peakSMSRate = Math.max(performanceMetrics.peakSMSRate, currentSMSRate);
    performanceMetrics.peakOTPRate = Math.max(performanceMetrics.peakOTPRate, currentOTPRate);
    
    // Adaptive performance tuning based on load
    if (currentSMSRate > PERFORMANCE_THRESHOLDS.HIGH_LOAD) {
        currentLoadLevel = 'HIGH';
        adaptiveCacheSize = Math.min(MAX_CACHE_SIZE, 50);  // Reduce cache for high load
        adaptiveDeduplicationTime = 2000;  // Shorter deduplication
        adaptiveCleanupInterval = 15000;   // More frequent cleanup
    } else if (currentSMSRate > PERFORMANCE_THRESHOLDS.MEDIUM_LOAD) {
        currentLoadLevel = 'MEDIUM';
        adaptiveCacheSize = Math.min(MAX_CACHE_SIZE, 75);
        adaptiveDeduplicationTime = 3500;
        adaptiveCleanupInterval = 25000;
    } else {
        currentLoadLevel = 'LOW';
        adaptiveCacheSize = MAX_CACHE_SIZE;
        adaptiveDeduplicationTime = 5000;
        adaptiveCleanupInterval = 30000;
    }
    
    // Store rates for trend analysis
    smsRates.push(currentSMSRate);
    otpRates.push(currentOTPRate);
    
    if (smsRates.length > 50) smsRates.shift();
    if (otpRates.length > 50) otpRates.shift();
}

// ===== ULTRA-OPTIMIZED SMS HOOK =====
const smsHook = Interceptor.attach(ObjC.classes.CTTelephonyCenter['+ defaultCenter'].address, {
    onEnter: function(args) {
        try {
            const timestamp = Date.now();
            smsCount++;
            
            // Enhanced SMS body extraction with performance optimization
            let smsBody = '';
            let extractionMethod = 'unknown';
            
            try {
                // Optimized argument extraction based on iOS version patterns
                const possibleArgs = [args[1], args[2], args[3], args[4]];
                for (let i = 0; i < possibleArgs.length; i++) {
                    const arg = possibleArgs[i];
                    if (arg && arg.toString() !== '0x0') {
                        const obj = new ObjC.Object(arg);
                        if (obj && obj.toString && obj.toString().length > 0) {
                            smsBody = obj.toString();
                            extractionMethod = `arg${i + 1}`;
                            break;
                        }
                    }
                }
            } catch (e) {
                // Enhanced fallback with performance tracking
                for (let i = 0; i < 6; i++) {
                    if (args[i] && args[i].toString() !== '0x0') {
                        smsBody = args[i].toString();
                        extractionMethod = `fallback${i}`;
                        break;
                    }
                }
            }
            
            // Skip processing if no valid SMS body found
            if (!smsBody || smsBody.length < 3) {
                return;
            }
            
            // Enhanced OTP processing with performance metrics
            const otpMatches = processSMS(smsBody, timestamp);
            
            if (otpMatches && otpMatches.length > 0) {
                otpCount++;
                
                // Enhanced logging with performance context
                console.log(`[+] Intercepted SMS (${extractionMethod}) with ${otpMatches.length} OTP(s): ${otpMatches.join(', ')}`);
                
                // Enhanced data transmission to Python
                const enhancedData = {
                    type: 'otp',
                    value: otpMatches[0],  // Primary OTP
                    allOTPs: otpMatches,   // All OTPs found
                    timestamp: timestamp,
                    smsCount: smsCount,
                    extractionMethod: extractionMethod,
                    loadLevel: currentLoadLevel,
                    performanceMetrics: {
                        cacheSize: SMS_CACHE.size,
                        processingTime: processingTimes[processingTimes.length - 1] || 0
                    }
                };
                
                send(enhancedData);
                
                // Performance summary with adaptive thresholds
                if (otpCount % 5 === 0) {  // More frequent updates for high performance
                    updateLoadLevel();
                    const elapsed = Date.now() - startTime;
                    const rate = (otpCount / (elapsed / 1000)).toFixed(2);
                    console.log(`[Performance] ${otpCount} OTPs in ${elapsed}ms (${rate}/sec) | Load: ${currentLoadLevel} | Cache: ${SMS_CACHE.size}`);
                }
            }
            
        } catch (error) {
            errorCount++;
            console.log(`[-] Hook error: ${error.message}`);
        }
    },
    
    onLeave: function(retval) {
        // Enhanced return value monitoring for debugging
        if (retval && retval.toString() !== '0x0') {
            // Optional: Monitor return values for performance analysis
        }
    }
});

// ===== ENHANCED TELEPHONY MONITORING =====
const telephonyHook = Interceptor.attach(ObjC.classes.CTTelephonyCenter['- postNotificationName:userInfo:'].address, {
    onEnter: function(args) {
        try {
            const notificationName = ObjC.Object(args[2]).toString();
            const timestamp = Date.now();
            
            // Enhanced notification filtering
            if (notificationName.includes('SMS') || notificationName.includes('Message') || 
                notificationName.includes('Telephony') || notificationName.includes('Call')) {
                
                const notificationData = {
                    type: 'notification',
                    name: notificationName,
                    timestamp: timestamp,
                    loadLevel: currentLoadLevel,
                    smsCount: smsCount,
                    otpCount: otpCount
                };
                
                send(notificationData);
            }
        } catch (e) {
            // Silent error handling for performance
        }
    }
});

// ===== ADAPTIVE MEMORY MANAGEMENT =====
setInterval(() => {
    const now = Date.now();
    
    // Adaptive cleanup based on load level
    for (const [key, timestamp] of SMS_CACHE.entries()) {
        if (now - timestamp > adaptiveCleanupInterval) {
            SMS_CACHE.delete(key);
        }
    }
    
    // Enhanced performance statistics
    updateLoadLevel();
    
    // Calculate rolling averages
    const avgProcessingTime = processingTimes.length > 0 ? 
        processingTimes.reduce((a, b) => a + b, 0) / processingTimes.length : 0;
    
    const avgSMSRate = smsRates.length > 0 ? 
        smsRates.reduce((a, b) => a + b, 0) / smsRates.length : 0;
    
    const avgOTPRate = otpRates.length > 0 ? 
        otpRates.reduce((a, b) => a + b, 0) / otpRates.length : 0;
    
    // Update performance metrics
    performanceMetrics.averageProcessingTime = avgProcessingTime;
    performanceMetrics.totalProcessingTime = now - startTime;
    
    // Enhanced stats logging
    console.log(`[Stats] SMS: ${smsCount} (${avgSMSRate.toFixed(2)}/sec avg) | OTPs: ${otpCount} (${avgOTPRate.toFixed(2)}/sec avg)`);
    console.log(`[Stats] Load: ${currentLoadLevel} | Cache: ${SMS_CACHE.size}/${adaptiveCacheSize} | Errors: ${errorCount}`);
    console.log(`[Stats] Processing: ${avgProcessingTime.toFixed(2)}ms avg | Dedup: ${adaptiveDeduplicationTime}ms | Cleanup: ${adaptiveCleanupInterval}ms`);
    
}, adaptiveCleanupInterval);

// ===== INTELLIGENT KEEP-ALIVE MECHANISM =====
let keepAliveInterval = setInterval(() => {
    // Adaptive heartbeat based on activity
    if (smsCount === 0) {
        console.log("[Keep-Alive] Script running, waiting for SMS...");
    } else if (currentLoadLevel === 'HIGH') {
        console.log(`[Keep-Alive] High load detected: ${currentLoadLevel} | Performance optimized`);
    } else {
        console.log(`[Keep-Alive] Normal operation | Load: ${currentLoadLevel} | Cache: ${SMS_CACHE.size}`);
    }
}, 60000);

// ===== ENHANCED CLEANUP AND RESOURCE MANAGEMENT =====
Process.on('unload', () => {
    clearInterval(keepAliveInterval);
    
    // Final performance report
    const totalElapsed = Date.now() - startTime;
    const finalSMSRate = (smsCount / (totalElapsed / 1000)).toFixed(2);
    const finalOTPRate = (otpCount / (totalElapsed / 1000)).toFixed(2);
    
    console.log(`[Final Report] Total Runtime: ${totalElapsed}ms`);
    console.log(`[Final Report] SMS Processed: ${smsCount} (${finalSMSRate}/sec)`);
    console.log(`[Final Report] OTPs Extracted: ${otpCount} (${finalOTPRate}/sec)`);
    console.log(`[Final Report] Peak SMS Rate: ${performanceMetrics.peakSMSRate.toFixed(2)}/sec`);
    console.log(`[Final Report] Peak OTP Rate: ${performanceMetrics.peakOTPRate.toFixed(2)}/sec`);
    console.log(`[Final Report] Average Processing Time: ${performanceMetrics.averageProcessingTime.toFixed(2)}ms`);
    console.log(`[Final Report] Cache Hit Rate: ${performanceMetrics.cacheHitRate}`);
    console.log(`[Final Report] Cache Miss Rate: ${performanceMetrics.cacheMissRate}`);
    console.log(`[Final Report] Error Count: ${errorCount}`);
    
    console.log("[Cleanup] Frida script unloading, all resources cleaned up...");
});

// ===== INITIALIZATION COMPLETE =====
console.log(`[Frida Hook] Ultra-performance SMS interception active with adaptive optimization...`);
console.log(`[Frida Hook] Initial cache size: ${MAX_CACHE_SIZE} | Deduplication: ${adaptiveDeduplicationTime}ms | Cleanup: ${adaptiveCleanupInterval}ms`);
console.log(`[Frida Hook] Monitoring Core Telephony framework with enhanced performance tracking...`);