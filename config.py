PROJECT_NAME = "E-COMMERCE SALES INTELLIGENCE"
DATASET_ROWS = 8000
RANDOM_SEED = 42
SYNTHETIC_DATA_NOTE = (
    "Synthetic dataset generated for educational and demonstration purposes only. "
    "This data does not represent actual business transactions."
)

RAW_DATA_PATH = "data/raw/ecommerce_sales.csv"
PROCESSED_DATA_PATH = "data/processed/cleaned_sales.csv"
NOTEBOOK_PATH = "notebooks/ecommerce_sales_analysis.ipynb"
BUSINESS_BRIEF_PATH = "reports/business_brief.pdf"
DETAILED_REPORT_PATH = "reports/detailed_analysis.pdf"

REQUIRED_COLUMNS = [
    "order_id",
    "order_date",
    "customer_id",
    "customer_name",
    "category",
    "product_name",
    "quantity",
    "unit_price",
    "amount",
    "payment_method",
    "region",
]

CATEGORIES = ["Electronics", "Fashion", "Home", "Books", "Sports", "Beauty"]
PAYMENT_METHODS = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery", "Wallet"]
REGIONS = ["North", "South", "East", "West", "Central"]

# Pricing ranges (min, max) per category for realistic synthetic data
CATEGORY_PRICE_RANGES = {
    "Electronics": (500, 50000),
    "Fashion": (300, 8000),
    "Home": (200, 15000),
    "Books": (150, 2000),
    "Sports": (250, 12000),
    "Beauty": (100, 6000),
}

CATEGORY_PRODUCTS = {
    "Electronics": ["Smartphone", "Laptop", "Headphones", "Smart Watch", "Tablet", "Bluetooth Speaker", "Camera"],
    "Fashion": ["T-Shirt", "Jeans", "Sneakers", "Jacket", "Dress", "Handbag", "Sunglasses"],
    "Home": ["Coffee Maker", "Bed Sheet Set", "Desk Lamp", "Cookware Set", "Storage Rack", "Wall Clock"],
    "Books": ["Business Novel", "Data Science Guide", "Self-Help Book", "Cookbook", "History Book", "Children's Book"],
    "Sports": ["Yoga Mat", "Dumbbell Set", "Running Shoes", "Cricket Bat", "Football", "Tennis Racket"],
    "Beauty": ["Face Cream", "Perfume", "Hair Dryer", "Makeup Kit", "Skincare Set", "Shampoo Pack"],
}

# Date range for synthetic data
START_DATE = "2023-01-01"
END_DATE = "2024-12-31"
