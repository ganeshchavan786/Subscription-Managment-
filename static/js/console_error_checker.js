/**
 * Console Error Checker & Debugger
 * Checks for errors in browser console and provides debugging information
 * 
 * Usage: Include this script in your page, it will automatically check for errors
 */

(function() {
    'use strict';
    
    const ErrorChecker = {
        errors: [],
        warnings: [],
        networkErrors: [],
        datatableErrors: [],
        
        init: function() {
            console.log('%c🔍 Console Error Checker Initialized', 'color: #667eea; font-weight: bold; font-size: 14px;');
            
            // Override console.error to capture errors
            const originalError = console.error;
            console.error = function(...args) {
                ErrorChecker.errors.push({
                    message: args.join(' '),
                    timestamp: new Date().toISOString(),
                    stack: new Error().stack
                });
                originalError.apply(console, args);
            };
            
            // Override console.warn to capture warnings
            const originalWarn = console.warn;
            console.warn = function(...args) {
                ErrorChecker.warnings.push({
                    message: args.join(' '),
                    timestamp: new Date().toISOString()
                });
                originalWarn.apply(console, args);
            };
            
            // Monitor fetch requests
            this.monitorNetworkRequests();
            
            // Check for DataTable errors
            this.checkDataTableErrors();
            
            // Check for common issues
            this.checkCommonIssues();
            
            // Make available globally
            window.ErrorChecker = ErrorChecker;
            
            // Auto-report on page unload
            window.addEventListener('beforeunload', () => {
                if (ErrorChecker.errors.length > 0 || ErrorChecker.warnings.length > 0) {
                    ErrorChecker.generateReport();
                }
            });
        },
        
        monitorNetworkRequests: function() {
            // Override fetch
            const originalFetch = window.fetch;
            window.fetch = function(...args) {
                return originalFetch.apply(this, args)
                    .then(response => {
                        if (!response.ok) {
                            ErrorChecker.networkErrors.push({
                                url: args[0],
                                status: response.status,
                                statusText: response.statusText,
                                timestamp: new Date().toISOString()
                            });
                        }
                        return response;
                    })
                    .catch(error => {
                        ErrorChecker.networkErrors.push({
                            url: args[0],
                            error: error.message,
                            timestamp: new Date().toISOString()
                        });
                        throw error;
                    });
            };
        },
        
        checkDataTableErrors: function() {
            // Check if DataTable is loaded
            if (typeof DataTable === 'undefined') {
                this.datatableErrors.push({
                    type: 'missing',
                    message: 'DataTable class not found. Make sure datatable.js is loaded.',
                    fix: 'Add <script src="/static/js/datatable.js"></script> to your page'
                });
            } else {
                // Check if DataTable can be instantiated
                try {
                    const testContainer = document.createElement('div');
                    testContainer.id = 'test-datatable-container';
                    testContainer.style.display = 'none';
                    document.body.appendChild(testContainer);
                    
                    const testTable = new DataTable('test-datatable-container', {
                        data: [],
                        columns: []
                    });
                    
                    document.body.removeChild(testContainer);
                } catch (error) {
                    this.datatableErrors.push({
                        type: 'initialization',
                        message: `DataTable initialization error: ${error.message}`,
                        fix: 'Check DataTable configuration and data format'
                    });
                }
            }
            
            // Check for DataTable containers without initialization
            const datatableContainers = document.querySelectorAll('[id*="DataTable"], [id*="datatable"]');
            datatableContainers.forEach(container => {
                if (!container.hasAttribute('data-initialized')) {
                    this.datatableErrors.push({
                        type: 'uninitialized',
                        message: `DataTable container found but not initialized: ${container.id}`,
                        fix: `Call initialization function for ${container.id}`
                    });
                }
            });
        },
        
        checkCommonIssues: function() {
            // Check for missing API_BASE
            if (typeof window.API_BASE === 'undefined') {
                this.warnings.push({
                    message: 'API_BASE is not defined. API calls may fail.',
                    fix: 'Define window.API_BASE = "/api" or your API base URL'
                });
            }
            
            // Check for missing authentication
            if (typeof window.getToken === 'undefined' && !localStorage.getItem('access_token')) {
                this.warnings.push({
                    message: 'No authentication token found. Some API calls may fail.',
                    fix: 'Ensure user is logged in and token is stored'
                });
            }
            
            // Check for jQuery or other dependencies if needed
            // Add more checks as needed
        },
        
        getErrors: function() {
            return {
                errors: this.errors,
                warnings: this.warnings,
                networkErrors: this.networkErrors,
                datatableErrors: this.datatableErrors,
                summary: {
                    totalErrors: this.errors.length,
                    totalWarnings: this.warnings.length,
                    totalNetworkErrors: this.networkErrors.length,
                    totalDataTableErrors: this.datatableErrors.length
                }
            };
        },
        
        printReport: function() {
            const report = this.getErrors();
            
            console.group('%c📊 Error Check Report', 'color: #667eea; font-weight: bold; font-size: 14px;');
            
            if (report.summary.totalErrors > 0) {
                console.group('%c❌ Errors', 'color: #dc3545; font-weight: bold;');
                report.errors.forEach((error, index) => {
                    console.error(`${index + 1}. ${error.message}`);
                });
                console.groupEnd();
            }
            
            if (report.summary.totalWarnings > 0) {
                console.group('%c⚠️ Warnings', 'color: #ffc107; font-weight: bold;');
                report.warnings.forEach((warning, index) => {
                    console.warn(`${index + 1}. ${warning.message || warning}`);
                });
                console.groupEnd();
            }
            
            if (report.summary.totalNetworkErrors > 0) {
                console.group('%c🌐 Network Errors', 'color: #dc3545; font-weight: bold;');
                report.networkErrors.forEach((error, index) => {
                    console.error(`${index + 1}. ${error.url}: ${error.status || error.error}`);
                });
                console.groupEnd();
            }
            
            if (report.summary.totalDataTableErrors > 0) {
                console.group('%c📊 DataTable Errors', 'color: #dc3545; font-weight: bold;');
                report.datatableErrors.forEach((error, index) => {
                    console.error(`${index + 1}. ${error.message}`);
                    if (error.fix) {
                        console.info(`   Fix: ${error.fix}`);
                    }
                });
                console.groupEnd();
            }
            
            if (report.summary.totalErrors === 0 && 
                report.summary.totalWarnings === 0 && 
                report.summary.totalNetworkErrors === 0 && 
                report.summary.totalDataTableErrors === 0) {
                console.log('%c✅ No errors or warnings found!', 'color: #28a745; font-weight: bold;');
            }
            
            console.groupEnd();
            
            return report;
        },
        
        generateReport: function() {
            const report = this.getErrors();
            const reportData = {
                timestamp: new Date().toISOString(),
                url: window.location.href,
                userAgent: navigator.userAgent,
                ...report
            };
            
            // Store in localStorage for retrieval
            try {
                localStorage.setItem('error_report', JSON.stringify(reportData));
            } catch (e) {
                console.warn('Could not save error report to localStorage');
            }
            
            return reportData;
        },
        
        exportReport: function() {
            const report = this.generateReport();
            const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `error_report_${new Date().getTime()}.json`;
            a.click();
            URL.revokeObjectURL(url);
        }
    };
    
    // Initialize when DOM is ready
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', () => ErrorChecker.init());
    } else {
        ErrorChecker.init();
    }
    
    // Add global functions
    window.checkConsoleErrors = function() {
        return ErrorChecker.printReport();
    };
    
    window.exportErrorReport = function() {
        return ErrorChecker.exportReport();
    };
    
    window.getErrorReport = function() {
        return ErrorChecker.getErrors();
    };
    
    // Auto-check after page load
    window.addEventListener('load', () => {
        setTimeout(() => {
            console.log('%c💡 Tip: Run checkConsoleErrors() to see error report', 'color: #667eea; font-style: italic;');
        }, 2000);
    });
    
})();

