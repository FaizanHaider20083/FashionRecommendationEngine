document.addEventListener('DOMContentLoaded', function() {
    // Sample product data
    const products = [
        {
            id: 1,
            name: "Classic Cotton T-Shirt",
            brand: "COMFORT ZONE",
            price: 29,
            image: "https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?w=400&h=400&fit=crop",
            colors: ["white", "black", "gray"],
            sizes: ["S", "M", "L", "XL"],
            category: "T-Shirts"
        },
        {
            id: 2,
            name: "Oversized Heavy Weight T-Shirt",
            brand: "STREETSTYLE",
            price: 45,
            image: "https://images.unsplash.com/photo-1503341504253-dff4815485f1?w=400&h=400&fit=crop",
            colors: ["black", "white"],
            sizes: ["M", "L", "XL", "2XL"],
            category: "T-Shirts"
        },
        {
            id: 3,
            name: "Full-Sleeve Zipper",
            brand: "URBAN WEAR",
            price: 68,
            image: "https://images.unsplash.com/photo-1556821840-3a63f95609a7?w=400&h=400&fit=crop",
            colors: ["navy", "black", "gray"],
            sizes: ["S", "M", "L", "XL"],
            category: "Hoodies"
        },
        {
            id: 4,
            name: "Vintage Denim Jacket",
            brand: "RETRO STYLE",
            price: 89,
            image: "https://images.unsplash.com/photo-1544966503-7cc5ac882d5c?w=400&h=400&fit=crop",
            colors: ["blue", "black"],
            sizes: ["M", "L", "XL"],
            category: "Jackets"
        },
        {
            id: 5,
            name: "Premium Cotton Hoodie",
            brand: "COMFORT ZONE",
            price: 75,
            image: "https://images.unsplash.com/photo-1578662996442-48f60103fc96?w=400&h=400&fit=crop",
            colors: ["gray", "black", "white"],
            sizes: ["S", "M", "L", "XL", "2XL"],
            category: "Hoodies"
        },
        {
            id: 6,
            name: "Casual Button-Up Shirt",
            brand: "PROFESSIONAL",
            price: 52,
            image: "https://images.unsplash.com/photo-1602810316693-3667d39e2e1b?w=400&h=400&fit=crop",
            colors: ["white", "blue", "black"],
            sizes: ["S", "M", "L", "XL"],
            category: "Shirts"
        },
        {
            id: 7,
            name: "Sports Performance Tee",
            brand: "ACTIVE WEAR",
            price: 38,
            image: "https://images.unsplash.com/photo-1571019613454-1cb2f99b2d8b?w=400&h=400&fit=crop",
            colors: ["blue", "red", "black"],
            sizes: ["XS", "S", "M", "L", "XL"],
            category: "T-Shirts"
        },
        {
            id: 8,
            name: "Minimalist Crewneck",
            brand: "SIMPLE STYLE",
            price: 42,
            image: "https://images.unsplash.com/photo-1516826957135-700dedea698c?w=400&h=400&fit=crop",
            colors: ["beige", "white", "gray"],
            sizes: ["S", "M", "L", "XL"],
            category: "T-Shirts"
        }
    ];

    // Dark Mode Functionality
    const darkModeToggle = document.getElementById('darkModeToggle');
    const sunIcon = document.getElementById('sunIcon');
    const moonIcon = document.getElementById('moonIcon');
    
    // Check for saved dark mode preference or default to system preference
    const savedTheme = localStorage.getItem('theme');
    const systemPrefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    // Apply initial theme
    if (savedTheme === 'dark' || (!savedTheme && systemPrefersDark)) {
        document.documentElement.classList.add('dark');
        updateIcons(true);
    } else {
        document.documentElement.classList.remove('dark');
        updateIcons(false);
    }
    
    // Dark mode toggle functionality
    darkModeToggle.addEventListener('click', function() {
        const isDark = document.documentElement.classList.toggle('dark');
        localStorage.setItem('theme', isDark ? 'dark' : 'light');
        updateIcons(isDark);
        
        // Add a subtle animation effect
        darkModeToggle.classList.add('animate-spin');
        setTimeout(() => {
            darkModeToggle.classList.remove('animate-spin');
        }, 300);
        
        // Show brief toast notification
        showThemeToast(isDark);
    });
    
    function updateIcons(isDark) {
        if (isDark) {
            sunIcon.classList.add('hidden');
            moonIcon.classList.remove('hidden');
        } else {
            sunIcon.classList.remove('hidden');
            moonIcon.classList.add('hidden');
        }
    }
    
    function showThemeToast(isDark) {
        // Create toast element
        const toast = document.createElement('div');
        toast.className = `fixed top-20 right-4 z-50 px-4 py-2 rounded-lg shadow-lg transform transition-all duration-300 ${
            isDark 
                ? 'bg-gray-800 text-white border border-gray-700' 
                : 'bg-white text-gray-800 border border-gray-200'
        }`;
        toast.innerHTML = `
            <div class="flex items-center space-x-2">
                <span>${isDark ? '🌙' : '☀️'}</span>
                <span class="text-sm font-medium">${isDark ? 'Dark' : 'Light'} mode activated</span>
            </div>
        `;
        
        // Add to page
        document.body.appendChild(toast);
        
        // Animate in
        setTimeout(() => {
            toast.style.transform = 'translateX(0)';
            toast.style.opacity = '1';
        }, 10);
        
        // Remove after 2 seconds
        setTimeout(() => {
            toast.style.transform = 'translateX(100%)';
            toast.style.opacity = '0';
            setTimeout(() => {
                document.body.removeChild(toast);
            }, 300);
        }, 2000);
    }

    // Products Functionality
    function renderProducts(productsToRender = products) {
        const productsGrid = document.getElementById('productsGrid');
        
        if (productsToRender.length === 0) {
            productsGrid.innerHTML = `
                <div class="col-span-full text-center py-12">
                    <p class="text-gray-500 dark:text-gray-400 text-lg">No products found</p>
                </div>
            `;
            return;
        }
        
        productsGrid.innerHTML = productsToRender.map(product => `
            <div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm hover:shadow-md transition-all duration-200 group cursor-pointer">
                <div class="aspect-square overflow-hidden rounded-t-lg bg-gray-100 dark:bg-gray-700">
                    <img src="${product.image}" alt="${product.name}" 
                         class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-200"
                         onerror="this.src='https://via.placeholder.com/400x400/e5e7eb/6b7280?text=Image'">
                </div>
                <div class="p-4">
                    <p class="text-xs text-gray-500 dark:text-gray-400 uppercase tracking-wide font-medium mb-1">${product.brand}</p>
                    <h3 class="text-sm font-medium text-gray-900 dark:text-white mb-2 line-clamp-2">${product.name}</h3>
                    <div class="flex items-center justify-between">
                        <span class="text-lg font-semibold text-gray-900 dark:text-white">$${product.price}</span>
                        <button class="px-3 py-1 bg-primary text-white text-xs rounded-md hover:bg-blue-600 transition-colors">
                            Add to Cart
                        </button>
                    </div>
                </div>
            </div>
        `).join('');
    }
    
    // Initialize products
    renderProducts();
    
    // Search functionality
    const searchInput = document.querySelector('input[placeholder="Search products..."]');
    if (searchInput) {
        searchInput.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            const filteredProducts = products.filter(product => 
                product.name.toLowerCase().includes(searchTerm) ||
                product.brand.toLowerCase().includes(searchTerm) ||
                product.category.toLowerCase().includes(searchTerm)
            );
            renderProducts(filteredProducts);
        });
    }
    
    // Mobile menu toggle
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', function() {
            // Mobile menu functionality can be added here
            console.log('Mobile menu clicked');
        });
    }
});

// Add some smooth animations
const style = document.createElement('style');
style.textContent = `
    @keyframes fade-in {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .animate-fade-in {
        animation: fade-in 0.3s ease-out;
    }
`;
document.head.appendChild(style); 