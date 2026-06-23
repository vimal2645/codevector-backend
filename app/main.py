from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import os

from app.database import engine, Base
from app import routers

# Create the database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="CodeVector Task - Fast Pagination")

# Include our API routes
app.include_router(routers.router)

# The UI Route (Embedded directly so you don't need extra folders)
@app.get("/", response_class=HTMLResponse)
def read_root():
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>CodeVector Product Browser</title>
        <script src="https://cdn.tailwindcss.com"></script>
    </head>
    <body class="bg-gray-100 p-8 font-sans">
        <div class="max-w-4xl mx-auto bg-white rounded-lg shadow-md p-6">
            <h1 class="text-2xl font-bold mb-6 text-gray-800">Product Browser (Cursor Pagination)</h1>
            
            <div class="flex gap-4 mb-6">
                <select id="categoryFilter" class="border p-2 rounded-md bg-white text-gray-700">
                    <option value="">All Categories</option>
                    <option value="Electronics">Electronics</option>
                    <option value="Clothing">Clothing</option>
                    <option value="Home">Home</option>
                    <option value="Books">Books</option>
                    <option value="Toys">Toys</option>
                    <option value="Sports">Sports</option>
                </select>
                <button onclick="applyFilter()" class="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700">Filter</button>
            </div>

            <div id="loading" class="hidden text-gray-500 mb-4">Loading products...</div>
            
            <div class="overflow-x-auto">
                <table class="min-w-full text-left text-sm whitespace-nowrap">
                    <thead class="uppercase tracking-wider border-b-2 bg-gray-50">
                        <tr>
                            <th class="px-4 py-3 text-gray-600">ID</th>
                            <th class="px-4 py-3 text-gray-600">Name</th>
                            <th class="px-4 py-3 text-gray-600">Category</th>
                            <th class="px-4 py-3 text-gray-600">Price</th>
                            <th class="px-4 py-3 text-gray-600">Created At</th>
                        </tr>
                    </thead>
                    <tbody id="productTable" class="border-b">
                        <!-- Products will be injected here via JavaScript -->
                    </tbody>
                </table>
            </div>

            <div class="mt-6 flex justify-between items-center">
                <button onclick="resetView()" class="text-blue-600 hover:underline">Reset to Top</button>
                <button id="nextBtn" onclick="loadNextPage()" class="bg-gray-800 text-white px-6 py-2 rounded-md hover:bg-gray-900 hidden">Next Page</button>
            </div>
        </div>

        <script>
            let currentCursor = null;
            let currentCategory = "";

            async function fetchProducts(cursor = null) {
                document.getElementById('loading').classList.remove('hidden');
                document.getElementById('nextBtn').classList.add('hidden');
                
                let url = `/api/products?limit=15`;
                if (currentCategory) url += `&category=${currentCategory}`;
                if (cursor) url += `&cursor=${cursor}`;

                try {
                    const response = await fetch(url);
                    const data = await response.json();
                    
                    const tbody = document.getElementById('productTable');
                    tbody.innerHTML = ''; // Clear current table

                    data.items.forEach(item => {
                        const dateObj = new Date(item.created_at);
                        const row = `
                            <tr class="hover:bg-gray-50 border-b">
                                <td class="px-4 py-3">${item.id}</td>
                                <td class="px-4 py-3 font-medium">${item.name}</td>
                                <td class="px-4 py-3"><span class="bg-gray-200 text-gray-700 px-2 py-1 rounded-full text-xs">${item.category}</span></td>
                                <td class="px-4 py-3">$${item.price.toFixed(2)}</td>
                                <td class="px-4 py-3 text-gray-500">${dateObj.toLocaleString()}</td>
                            </tr>
                        `;
                        tbody.innerHTML += row;
                    });

                    currentCursor = data.next_cursor;
                    if (currentCursor) {
                        document.getElementById('nextBtn').classList.remove('hidden');
                    }
                } catch (error) {
                    console.error("Error fetching data:", error);
                } finally {
                    document.getElementById('loading').classList.add('hidden');
                }
            }

            function applyFilter() {
                currentCategory = document.getElementById('categoryFilter').value;
                currentCursor = null; 
                fetchProducts();
            }

            function loadNextPage() {
                if (currentCursor) {
                    fetchProducts(currentCursor);
                }
            }

            function resetView() {
                document.getElementById('categoryFilter').value = "";
                applyFilter();
            }

            fetchProducts();
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)