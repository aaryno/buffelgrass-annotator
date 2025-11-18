# Security Fix - Remove Exposed Credentials

## Issue
GitHub detected hardcoded credentials in repository `aaryno/buffelgrass-annotator`

## Affected Files
- `cvat/windows-package*/start-cvat.bat` - Contains hardcoded password `buffelgrass2024`
- `cvat/windows-package*/RESET-PASSWORD.bat` - Contains hardcoded password
- Possibly other documentation files with example credentials

## Immediate Actions Required

### 1. Remove Sensitive Files from Git History

```bash
cd ~/asdm

# Install git-filter-repo if not already installed
brew install git-filter-repo

# Remove the problematic files from entire git history
git filter-repo --path cvat/windows-package-dist --invert-paths --force
git filter-repo --path cvat/windows-package/START-CVAT.bat --invert-paths --force
git filter-repo --path cvat/windows-package/RESET-PASSWORD.bat --invert-paths --force

# Alternative: Use BFG Repo Cleaner (faster for large repos)
# brew install bfg
# bfg --delete-files START-CVAT.bat
# bfg --replace-text passwords.txt  # Create file with "buffelgrass2024==>***REMOVED***"
```

### 2. Force Push to GitHub

```bash
# DANGER: This rewrites history - coordinate with collaborators first!
git push origin --force --all
git push origin --force --tags
```

### 3. Change All CVAT Passwords

Since the password is exposed, change it immediately:

**On your Mac:**
```bash
make cvat-start
docker exec cvat_server python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); user = User.objects.get(username='annotator'); user.set_password('NEW_SECURE_PASSWORD_HERE'); user.save()"
```

**For collaborators:**
They need to update their local instances too, or use `RESET-PASSWORD.bat` with new password.

### 4. Update .gitignore

Already done, but verify:
```bash
cat .gitignore | grep cvat
# Should show:
# .cvat.env
# cvat/windows-package-dist/
```

### 5. Regenerate Windows Package

```bash
# Update START-CVAT.bat to NOT include hardcoded password
# Use environment variable or prompt user instead

# Regenerate package
./cvat/windows-package/PACKAGE-FOR-COLLABORATOR.sh
```

## Better Approach: No Hardcoded Passwords

### Update START-CVAT.bat

Replace hardcoded password section with:

```batch
REM Don't hardcode password - prompt or use environment variable
if not defined CVAT_PASSWORD (
    set /p CVAT_PASSWORD="Enter CVAT password: "
)

docker exec cvat_server python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('annotator', 'annotator@localhost', '%CVAT_PASSWORD%')"
```

Or create a separate credential setup script:

```batch
REM SETUP-CREDENTIALS.bat (run once, saves to Windows Credential Manager)
cmdkey /generic:CVAT /user:annotator /pass
```

## Lessons Learned

1. ❌ Never commit credentials to git, even in "example" files
2. ✅ Use environment variables or credential managers
3. ✅ Add sensitive file patterns to .gitignore BEFORE first commit
4. ✅ Use git hooks to prevent credential commits (pre-commit)
5. ✅ Scan for secrets before pushing (use tools like truffleHog, git-secrets)

## Prevention Going Forward

### Install pre-commit hooks:

```bash
# Install pre-commit
pip install pre-commit

# Create .pre-commit-config.yaml
cat > .pre-commit-config.yaml << 'EOF'
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: detect-private-key
      - id: check-added-large-files
  
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.4.0
    hooks:
      - id: detect-secrets
        args: ['--baseline', '.secrets.baseline']
EOF

# Install hooks
pre-commit install

# Scan existing files
pre-commit run --all-files
```

## Status

- [ ] Remove files from git history
- [ ] Force push cleaned history
- [ ] Change CVAT passwords
- [ ] Update START-CVAT.bat (no hardcoded pwd)
- [ ] Regenerate Windows package
- [ ] Install pre-commit hooks
- [ ] Notify collaborators of password change

## References

- [GitHub: Removing sensitive data](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
- [git-filter-repo](https://github.com/newren/git-filter-repo)
- [BFG Repo-Cleaner](https://rtyley.github.io/bfg-repo-cleaner/)









