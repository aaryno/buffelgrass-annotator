#!/bin/bash
# Monitor chip extraction progress

EXPECTED_TOTAL=3904
BUCKET="gs://tumamoc-2023/training_chips/1024x1024/"

echo "🔍 Monitoring chip extraction progress..."
echo "Expected total: $EXPECTED_TOTAL chips"
echo ""

while true; do
    # Count current chips
    COUNT=$(gcloud --configuration=asdm storage ls --recursive "$BUCKET" 2>/dev/null | grep -c "\.png$")
    if [ -z "$COUNT" ] || [ "$COUNT" = "" ]; then
        COUNT=0
    fi
    
    # Calculate percentage
    if [ "$COUNT" -eq 0 ]; then
        PERCENT=0
    else
        PERCENT=$(( COUNT * 100 / EXPECTED_TOTAL ))
    fi
    
    # Progress bar
    BAR_LENGTH=50
    FILLED=$(( PERCENT * BAR_LENGTH / 100 ))
    BAR=$(printf '%*s' "$FILLED" | tr ' ' '█')
    EMPTY=$(printf '%*s' "$((BAR_LENGTH - FILLED))" | tr ' ' '░')
    
    # Clear line and print progress
    echo -ne "\r[$BAR$EMPTY] $PERCENT% ($COUNT/$EXPECTED_TOTAL chips)"
    
    # Check if complete
    if [ "$COUNT" -ge "$EXPECTED_TOTAL" ]; then
        echo ""
        echo ""
        echo "✅ Extraction complete! $COUNT chips ready"
        break
    fi
    
    # Wait 10 seconds before next check
    sleep 10
done

echo ""
echo "📊 Chips by folder:"
for i in {01..10}; do
    folder_count=$(gcloud --configuration=asdm storage ls "$BUCKET$i/" 2>/dev/null | grep -c "\.png$" || echo 0)
    echo "   Folder $i: $folder_count chips"
done

echo ""
echo "✅ Ready to download to VM!"

