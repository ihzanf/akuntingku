/**
 * Akuntingku - Main Application JavaScript
 * Premium Fintech Accounting App
 */

(function() {
  'use strict';

  // ============================================
  // Sidebar Toggle (Mobile)
  // ============================================
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');

  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', function() {
      sidebar.classList.toggle('open');

      // Update aria-expanded
      const isOpen = sidebar.classList.contains('open');
      sidebarToggle.setAttribute('aria-expanded', isOpen);
    });

    // Close sidebar when clicking outside on mobile
    document.addEventListener('click', function(e) {
      if (window.innerWidth <= 1024) {
        if (!sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
          sidebar.classList.remove('open');
        }
      }
    });

    // Close sidebar on escape key
    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape' && sidebar.classList.contains('open')) {
        sidebar.classList.remove('open');
        sidebarToggle.focus();
      }
    });
  }

  // ============================================
  // Auto-dismiss Alerts
  // ============================================
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(function(alert) {
    setTimeout(function() {
      alert.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-10px)';
      setTimeout(function() {
        alert.remove();
      }, 300);
    }, 5000);
  });

  // ============================================
  // Form Validation Enhancement
  // ============================================
  const forms = document.querySelectorAll('form[data-validate]');
  forms.forEach(function(form) {
    form.addEventListener('submit', function(e) {
      let isValid = true;
      const requiredInputs = form.querySelectorAll('[required]');

      requiredInputs.forEach(function(input) {
        if (!input.value.trim()) {
          isValid = false;
          input.classList.add('error');

          // Add error message if not exists
          if (!input.nextElementSibling || !input.nextElementSibling.classList.contains('form-error')) {
            const error = document.createElement('div');
            error.className = 'form-error';
            error.textContent = 'This field is required';
            input.parentNode.insertBefore(error, input.nextSibling);
          }
        } else {
          input.classList.remove('error');
          const error = input.nextElementSibling;
          if (error && error.classList.contains('form-error')) {
            error.remove();
          }
        }
      });

      if (!isValid) {
        e.preventDefault();
        const firstError = form.querySelector('.form-input.error, .form-select.error');
        if (firstError) {
          firstError.focus();
        }
      }
    });
  });

  // Clear error state on input
  const inputs = document.querySelectorAll('.form-input, .form-select');
  inputs.forEach(function(input) {
    input.addEventListener('input', function() {
      if (this.classList.contains('error')) {
        this.classList.remove('error');
        const error = this.nextElementSibling;
        if (error && error.classList.contains('form-error')) {
          error.remove();
        }
      }
    });
  });

  // ============================================
  // Dropdown Menus
  // ============================================
  const dropdowns = document.querySelectorAll('.dropdown');
  dropdowns.forEach(function(dropdown) {
    const trigger = dropdown.querySelector('[data-dropdown-trigger]');
    const menu = dropdown.querySelector('.dropdown-menu');

    if (trigger && menu) {
      // Toggle on click
      trigger.addEventListener('click', function(e) {
        e.stopPropagation();
        dropdowns.forEach(function(d) {
          if (d !== dropdown) {
            d.classList.remove('active');
          }
        });
        dropdown.classList.toggle('active');
      });

      // Close on click outside
      document.addEventListener('click', function() {
        dropdown.classList.remove('active');
      });

      // Handle menu item clicks
      const items = menu.querySelectorAll('.dropdown-item');
      items.forEach(function(item) {
        item.addEventListener('click', function() {
          dropdown.classList.remove('active');
        });
      });
    }
  });

  // ============================================
  // Tabs
  // ============================================
  const tabContainers = document.querySelectorAll('.tabs');
  tabContainers.forEach(function(container) {
    const tabs = container.querySelectorAll('.tab');
    const tabId = container.dataset.tabs;

    tabs.forEach(function(tab) {
      tab.addEventListener('click', function() {
        const target = this.dataset.tab;

        // Update active tab
        tabs.forEach(function(t) {
          t.classList.remove('active');
        });
        this.classList.add('active');

        // Update tab content
        if (tabId) {
          const contents = document.querySelectorAll('[data-tabs="' + tabId + '"]');
          contents.forEach(function(content) {
            const panels = content.querySelectorAll('.tab-content');
            panels.forEach(function(panel) {
              panel.classList.remove('active');
            });
            const targetPanel = content.querySelector('[data-tab-content="' + target + '"]');
            if (targetPanel) {
              targetPanel.classList.add('active');
            }
          });
        } else {
          const parent = container.parentElement;
          const contents = parent.querySelectorAll('.tab-content');
          contents.forEach(function(content) {
            content.classList.remove('active');
          });
          const targetPanel = parent.querySelector('[data-tab-content="' + target + '"]');
          if (targetPanel) {
            targetPanel.classList.add('active');
          }
        }
      });
    });
  });

  // ============================================
  // Modal Handling
  // ============================================
  const modalTriggers = document.querySelectorAll('[data-modal-trigger]');
  modalTriggers.forEach(function(trigger) {
    trigger.addEventListener('click', function(e) {
      e.preventDefault();
      const modalId = this.dataset.modalTrigger;
      const modal = document.getElementById(modalId);
      if (modal) {
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';

        // Focus first input
        const firstInput = modal.querySelector('input, select, textarea');
        if (firstInput) {
          setTimeout(function() {
            firstInput.focus();
          }, 100);
        }
      }
    });
  });

  const modalOverlays = document.querySelectorAll('.modal-overlay');
  modalOverlays.forEach(function(overlay) {
    overlay.addEventListener('click', function(e) {
      if (e.target === overlay) {
        closeModal(overlay);
      }
    });
  });

  const modalCloses = document.querySelectorAll('.modal-close');
  modalCloses.forEach(function(close) {
    close.addEventListener('click', function() {
      const modal = this.closest('.modal-overlay');
      if (modal) {
        closeModal(modal);
      }
    });
  });

  function closeModal(modal) {
    modal.classList.remove('active');
    document.body.style.overflow = '';
  }

  // Close modal on escape
  document.addEventListener('keydown', function(e) {
    if (e.key === 'Escape') {
      const activeModal = document.querySelector('.modal-overlay.active');
      if (activeModal) {
        closeModal(activeModal);
      }
    }
  });

  // ============================================
  // Confirm Delete Actions
  // ============================================
  const deleteButtons = document.querySelectorAll('[data-confirm-delete]');
  deleteButtons.forEach(function(btn) {
    btn.addEventListener('click', function(e) {
      const message = this.dataset.confirmDelete || 'Are you sure you want to delete this item?';
      if (!confirm(message)) {
        e.preventDefault();
      }
    });
  });

  // ============================================
  // Number Formatting
  // ============================================
  function formatCurrency(value, currency = 'IDR') {
    const num = parseFloat(value) || 0;
    return new Intl.NumberFormat('id-ID', {
      style: 'currency',
      currency: currency,
      minimumFractionDigits: 0,
      maximumFractionDigits: 0
    }).format(num);
  }

  function formatNumber(value) {
    const num = parseFloat(value) || 0;
    return new Intl.NumberFormat('id-ID').format(num);
  }

  // Format currency on blur for inputs with data-currency attribute
  const currencyInputs = document.querySelectorAll('[data-currency]');
  currencyInputs.forEach(function(input) {
    input.addEventListener('blur', function() {
      const value = parseFloat(this.value.replace(/[^\d.-]/g, '')) || 0;
      this.value = formatNumber(value);
    });

    // Remove formatting on focus
    input.addEventListener('focus', function() {
      this.value = this.value.replace(/[^\d.-]/g, '');
    });
  });

  // ============================================
  // Date Formatting
  // ============================================
  function formatDate(dateString) {
    const date = new Date(dateString);
    return new Intl.DateTimeFormat('id-ID', {
      day: 'numeric',
      month: 'short',
      year: 'numeric'
    }).format(date);
  }

  // Format dates on load
  const dateElements = document.querySelectorAll('[data-format-date]');
  dateElements.forEach(function(el) {
    const dateString = el.textContent.trim();
    if (dateString) {
      el.textContent = formatDate(dateString);
    }
  });

  // ============================================
  // Search with URL params
  // ============================================
  const searchForms = document.querySelectorAll('[data-search-form]');
  searchForms.forEach(function(form) {
    const searchInput = form.querySelector('[data-search-input]');
    const submitBtn = form.querySelector('[data-search-submit]');

    if (searchInput) {
      // Submit on enter
      searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
          e.preventDefault();
          form.submit();
        }
      });

      // Clear search
      searchInput.addEventListener('input', function() {
        if (this.value === '') {
          form.submit();
        }
      });
    }
  });

  // ============================================
  // Lazy Load Images
  // ============================================
  if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver(function(entries) {
      entries.forEach(function(entry) {
        if (entry.isIntersecting) {
          const img = entry.target;
          if (img.dataset.src) {
            img.src = img.dataset.src;
            img.removeAttribute('data-src');
          }
          img.classList.add('loaded');
          imageObserver.unobserve(img);
        }
      });
    });

    const lazyImages = document.querySelectorAll('[data-src]');
    lazyImages.forEach(function(img) {
      imageObserver.observe(img);
    });
  }

  // ============================================
  // Skeleton Loading
  // ============================================
  function showSkeleton(container) {
    container.innerHTML = `
      <div class="skeleton" style="height: 20px; width: 60%; margin-bottom: 12px;"></div>
      <div class="skeleton" style="height: 16px; width: 100%; margin-bottom: 8px;"></div>
      <div class="skeleton" style="height: 16px; width: 80%; margin-bottom: 8px;"></div>
      <div class="skeleton" style="height: 16px; width: 90%;"></div>
    `;
  }

  // ============================================
  // Toast Notifications
  // ============================================
  window.showToast = function(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = 'toast toast-' + type;
    toast.innerHTML = `
      <span>${message}</span>
      <button class="toast-close" aria-label="Close">&times;</button>
    `;

    // Add toast styles if not exist
    if (!document.getElementById('toast-styles')) {
      const styles = document.createElement('style');
      styles.id = 'toast-styles';
      styles.textContent = `
        .toast {
          position: fixed;
          bottom: 24px;
          right: 24px;
          padding: 14px 20px;
          border-radius: 8px;
          font-size: 14px;
          font-weight: 500;
          display: flex;
          align-items: center;
          gap: 12px;
          box-shadow: 0 4px 12px rgba(0,0,0,0.15);
          z-index: 9999;
          animation: toastIn 0.3s ease;
        }
        .toast-info { background: #2563EB; color: white; }
        .toast-success { background: #2D7D4F; color: white; }
        .toast-error { background: #C0392B; color: white; }
        .toast-warning { background: #C9A84C; color: white; }
        .toast-close {
          background: none;
          border: none;
          color: inherit;
          font-size: 20px;
          cursor: pointer;
          opacity: 0.8;
        }
        .toast-close:hover { opacity: 1; }
        @keyframes toastIn {
          from { transform: translateY(20px); opacity: 0; }
          to { transform: translateY(0); opacity: 1; }
        }
      `;
      document.head.appendChild(styles);
    }

    document.body.appendChild(toast);

    const closeBtn = toast.querySelector('.toast-close');
    closeBtn.addEventListener('click', function() {
      toast.style.animation = 'toastIn 0.3s ease reverse';
      setTimeout(function() {
        toast.remove();
      }, 300);
    });

    setTimeout(function() {
      if (toast.parentNode) {
        toast.style.animation = 'toastIn 0.3s ease reverse';
        setTimeout(function() {
          if (toast.parentNode) {
            toast.remove();
          }
        }, 300);
      }
    }, 5000);
  };

  // ============================================
  // Initialize Charts
  // ============================================
  window.initChart = function(canvasId, config) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    const defaultConfig = {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: {
            usePointStyle: true,
            padding: 20,
            font: {
              family: "'Inter', sans-serif",
              size: 12
            }
          }
        }
      }
    };

    const mergedConfig = Object.assign({}, defaultConfig, config);
    return new Chart(ctx, mergedConfig);
  };

  // ============================================
  // Print Functionality
  // ============================================
  window.printPage = function() {
    window.print();
  };

  // ============================================
  // Export Functions
  // ============================================
  window.exportTable = function(tableId, filename, format) {
    const table = document.getElementById(tableId);
    if (!table) return;

    if (format === 'csv') {
      exportToCSV(table, filename);
    } else if (format === 'pdf') {
      // PDF export would require additional library
      console.log('PDF export requires additional setup');
    }
  };

  function exportToCSV(table, filename) {
    const rows = table.querySelectorAll('tr');
    let csv = [];

    rows.forEach(function(row) {
      const cols = row.querySelectorAll('th, td');
      const rowData = [];
      cols.forEach(function(col) {
        // Skip action columns
        if (!col.classList.contains('table-actions')) {
          let text = col.innerText.trim().replace(/"/g, '""');
          rowData.push('"' + text + '"');
        }
      });
      csv.push(rowData.join(','));
    });

    const csvContent = csv.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = filename + '.csv';
    link.click();
  }

  // ============================================
  // Keyboard Shortcuts
  // ============================================
  document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + K for search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
      e.preventDefault();
      const searchInput = document.querySelector('[data-search-input]');
      if (searchInput) {
        searchInput.focus();
      }
    }

    // Ctrl/Cmd + N for new (if in list view)
    if ((e.ctrlKey || e.metaKey) && e.key === 'n') {
      const newBtn = document.querySelector('[data-new-trigger]');
      if (newBtn) {
        e.preventDefault();
        newBtn.click();
      }
    }
  });

  // ============================================
  // Initialize on DOM Ready
  // ============================================
  document.addEventListener('DOMContentLoaded', function() {
    // Add loaded class to body
    document.body.classList.add('loaded');

    // Initialize Lucide icons if available
    if (typeof lucide !== 'undefined') {
      lucide.createIcons();
    }
  });

})();
