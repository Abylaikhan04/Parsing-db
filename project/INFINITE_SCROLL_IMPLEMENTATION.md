# Infinite Scroll Implementation (API-Based Pagination)

## Overview
Implemented infinite scroll functionality that loads 20 restaurants initially and automatically loads 20 more when user scrolls to the bottom of the list.

## Changes Made

### 1. API Backend (`/api/restaurants.php`)
- **Added pagination parameters**: `?page=1&per_page=20`
- **Returns paginated data**:
  ```json
  {
    "data": [...restaurants...],
    "pagination": {
      "page": 1,
      "per_page": 20,
      "total": 150,
      "total_pages": 8,
      "has_more": true
    }
  }
  ```
- Uses `LIMIT` and `OFFSET` for efficient database queries
- Returns `has_more` flag to indicate if more restaurants are available

### 2. Frontend State Management (`script.js`)
Added pagination variables:
```javascript
let currentPage = 1;           // Current page number
let isLoadingMore = false;     // Prevents duplicate loading
let hasMoreRestaurants = true; // Flag from API response
const RESTAURANTS_PER_PAGE = 20;
```

### 3. Load Restaurants Function
Modified `loadRestaurants()`:
- On page 1: Resets `allRestaurants = []` and shows loader
- On page 2+: Appends new restaurants to existing array
- Increments `currentPage` on scroll
- Updates `hasMoreRestaurants` from API response
- Example flow:
  - Initial: Load page 1 → `allRestaurants` has 20 items
  - Scroll: Load page 2 → `allRestaurants` has 40 items
  - Scroll: Load page 3 → `allRestaurants` has 60 items
  - Continue until `has_more = false`

### 4. Display Results Function
Simplified `displayResults()`:
- **Before**: Sliced `filteredRestaurants` to show only first 20
- **After**: Renders ALL restaurants in `filteredRestaurants` array
- When new page loads, `applyFilters()` is called which updates display

### 5. Scroll Listener
Added to `restaurantsList` element in `initMap()`:
```javascript
restaurantsList.addEventListener('scroll', () => {
    const scrollTop = restaurantsList.scrollTop;
    const scrollHeight = restaurantsList.scrollHeight;
    const clientHeight = restaurantsList.clientHeight;
    
    // If scrolled near bottom (200px threshold)
    if (scrollTop + clientHeight >= scrollHeight - 200) {
        if (!isLoadingMore && hasMoreRestaurants) {
            currentPage++;
            loadRestaurants();
        }
    }
});
```

### 6. Removed Old Implementation
Deleted conflicting client-side pagination:
- ❌ `setupInfiniteScroll()` function (used `sidebarInner` element and `filteredRestaurants` array slicing)
- ❌ `loadMoreRestaurants()` function (client-side array manipulation)
- ❌ `displayedRestaurantsCount` variable (no longer needed)

## User Flow

### Initial Load
1. User opens website
2. `loadRestaurants()` called with `currentPage = 1`
3. API returns 20 restaurants + pagination metadata
4. Restaurants displayed in list
5. Scroll listener attached to list

### Scroll to Bottom
1. User scrolls to bottom of restaurant list
2. Scroll listener detects threshold (200px from bottom)
3. Checks: `!isLoadingMore && hasMoreRestaurants`
4. Increments `currentPage++` (now = 2)
5. Calls `loadRestaurants()` which:
   - Sets `isLoadingMore = true`
   - Fetches `/api/restaurants.php?page=2&per_page=20`
   - Appends 20 new restaurants to `allRestaurants` array
   - Updates `hasMoreRestaurants` from API
   - Calls `applyFilters()` → `displayResults()`
   - Sets `isLoadingMore = false`
6. New restaurants appear at bottom of list
7. User can continue scrolling to load page 3, 4, etc.

### With Filters/Search
- Filters (type, rating, radius, price) work on loaded restaurants
- Client-side filtering applied to `allRestaurants` → `filteredRestaurants`
- As user scrolls and loads more pages, filters are reapplied
- Search works the same way

## Technical Details

### Performance
- Only loads 20 restaurants per request (not all data at once)
- Database uses `LIMIT` and `OFFSET` for efficient queries
- Duplicate loading prevented by `isLoadingMore` flag
- Stops loading when `hasMoreRestaurants = false`

### Edge Cases Handled
- **No more restaurants**: When `pagination.has_more = false`, stops loading
- **Duplicate requests**: `isLoadingMore` flag prevents multiple simultaneous requests
- **Filters applied**: Filters work on all loaded restaurants (cumulative)
- **Empty results**: Shows "Not found" message if no restaurants match

### Browser Compatibility
- Uses standard `addEventListener('scroll')` - works in all modern browsers
- Scroll element: `restaurantsList` (div with class `.restaurants-list`)
- Threshold: 200px from bottom (adjustable)

## Testing Checklist

✅ Initial load shows 20 restaurants
✅ Scroll to bottom loads 20 more restaurants
✅ Can scroll multiple times (load page 3, 4, 5...)
✅ Stops loading when all restaurants loaded
✅ No duplicate loading requests
✅ Filters work with loaded restaurants
✅ Search works with loaded restaurants
✅ No JavaScript errors in console

## Files Modified

1. `/api/restaurants.php` - Added pagination support
2. `/httpdocs/script.js` - Infinite scroll implementation
   - Lines 218-222: Pagination variables
   - Lines 392-537: `loadRestaurants()` function
   - Lines 778-803: `displayResults()` function (simplified)
   - Lines 2381-2393: Scroll listener

## API Example

Request:
```
GET /api/restaurants.php?page=1&per_page=20
```

Response:
```json
{
  "data": [
    {
      "id": 1,
      "name": "Ocean Street",
      "latitude": 43.2567,
      "longitude": 76.9286,
      "rating": 4.5,
      ...
    },
    ... 19 more restaurants ...
  ],
  "pagination": {
    "page": 1,
    "per_page": 20,
    "total": 150,
    "total_pages": 8,
    "has_more": true
  }
}
```

## Next Steps (Optional Improvements)

1. **Loading indicator**: Show spinner while loading more restaurants
2. **Error handling**: Better UX if API fails during scroll
3. **Preload**: Load next page when user is 50% down (before reaching bottom)
4. **Cache**: Cache loaded pages in localStorage for faster reload
5. **Virtual scrolling**: For very large lists (1000+ restaurants)

## Notes

- This implementation uses **API-based pagination** (server-side)
- Old implementation used **client-side pagination** (array slicing)
- New approach is more efficient for large datasets
- Works seamlessly with existing filters and search
- Compatible with Google Maps marker display
