#!/usr/bin/env bash
set -euo pipefail

# Cleanup sensitive data from Git history
# WARNING: This rewrites history - coordinate with collaborators first!

echo "🔒 Git History Cleanup - Remove Exposed Credentials"
echo "=================================================="
echo ""
echo "⚠️  WARNING: This will rewrite git history!"
echo "⚠️  All collaborators will need to re-clone the repo"
echo ""
read -p "Continue? (type 'yes' to proceed): " confirm

if [ "$confirm" != "yes" ]; then
    echo "Aborted."
    exit 1
fi

echo ""
echo "Step 1: Installing git-filter-repo..."
if ! command -v git-filter-repo &> /dev/null; then
    brew install git-filter-repo
fi

echo ""
echo "Step 2: Creating password replacement file..."
cat > /tmp/passwords.txt << 'EOF'
1976Weather1!==>***REMOVED***
buffelgrass2024==>***REMOVED***
aaryno==>***USER***
EOF

echo ""
echo "Step 3: Backing up current repo..."
cd ..
cp -r asdm asdm-backup-$(date +%Y%m%d-%H%M%S)
cd asdm

echo ""
echo "Step 4: Removing sensitive files from history..."
git filter-repo --path cvat/windows-package-dist --invert-paths --force

echo ""
echo "Step 5: Replacing passwords in all remaining files..."
git filter-repo --replace-text /tmp/passwords.txt --force

echo ""
echo "✅ History cleaned!"
echo ""
echo "Next steps:"
echo "  1. Review the changes: git log --all --oneline"
echo "  2. Force push: git push origin --force --all"
echo "  3. Change your CVAT password immediately"
echo "  4. Notify collaborators to re-clone the repo"
echo ""
echo "⚠️  Consider these passwords compromised!"
echo ""









