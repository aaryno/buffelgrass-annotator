# Quick Security Fix Guide

## 🚨 CRITICAL: Two Passwords Exposed in Git

GitHub detected these credentials in your repository:

1. **`buffelgrass2024`** - Demo CVAT password (low risk)
2. **`1976Weather1!`** - Your personal password ⚠️ **HIGH RISK**

## ⚡ Immediate Actions (Do This Now!)

### 1. Clean Git History (10 minutes)

```bash
cd ~/asdm

# Run the cleanup script
./cleanup-git-history.sh

# When prompted, type: yes
```

This will:
- Remove `cvat/windows-package-dist/` from all history
- Replace both passwords with `***REMOVED***` everywhere
- Create a backup of your repo first

### 2. Force Push Cleaned History

```bash
# After cleanup completes:
git push origin --force --all
git push origin --force --tags
```

⚠️ **Warning**: This rewrites history. Collaborators must re-clone.

### 3. Change All Passwords Immediately

**Change your personal password everywhere you used `1976Weather1!`:**
- [ ] Email accounts
- [ ] Cloud services (GCP, AWS, etc.)
- [ ] CVAT instances
- [ ] Any other services

**Why?** The password was publicly visible on GitHub!

### 4. Rotate CVAT Password

```bash
# Start CVAT
make cvat-start

# Change password
docker exec cvat_server python manage.py shell << 'EOF'
from django.contrib.auth import get_user_model
User = get_user_model()
user = User.objects.get(username='aaryno')
user.set_password('NEW_SECURE_PASSWORD_HERE')
user.save()
print('Password changed!')
EOF
```

## 📋 Complete Checklist

- [ ] Run `./cleanup-git-history.sh`
- [ ] Force push to GitHub
- [ ] Change personal password everywhere
- [ ] Change CVAT password
- [ ] Enable 2FA on GitHub
- [ ] Install git-secrets (prevent future leaks)
- [ ] Notify collaborators (if any)

## 🛡️ Prevent Future Leaks

### Install git-secrets

```bash
# Install
brew install git-secrets

# Setup for this repo
cd ~/asdm
git secrets --install
git secrets --register-aws

# Add custom patterns
git secrets --add 'password.*=.*'
git secrets --add '[0-9]{4}[A-Z][a-z]+[0-9]+'  # Matches pattern like 1976Weather1

# Scan existing files
git secrets --scan
```

### Update .gitignore (Already Done)

```
.cvat.env
cvat/windows-package-dist/
```

## ❓ FAQ

**Q: Will this break my collaborators' repos?**
A: Yes. They'll need to delete their local clone and re-clone from GitHub after you force push.

**Q: Is my password definitely compromised?**
A: Assume yes. GitHub's secret scanning means it was detected, and potentially others saw it too.

**Q: What about the `.cvat.env` file?**
A: It was never committed (you added it to .gitignore in time). Only the passwords in other files were exposed.

**Q: Should I delete the GitHub repo and start over?**
A: No need if you follow this guide. Cleaning history and force pushing is sufficient.

## 🆘 Need Help?

1. **Don't panic** - Follow steps above
2. **Change passwords first** - Even if cleanup fails
3. **GitHub has detected it** - So assume it's public
4. **Force push ASAP** - Clean history as soon as possible

## 📞 Support

- GitHub docs: https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- git-filter-repo: https://github.com/newren/git-filter-repo

---

**Time to complete: 15-20 minutes**
**Priority: URGENT - Do this today!**









