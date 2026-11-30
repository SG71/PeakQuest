export function isValidEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(value ?? '').trim())
}

export function validatePhone(value) {
  if (!String(value ?? '').trim()) return 'Phone number is required.'
  return /^[0-9]{10}$/.test(String(value).trim())
    ? ''
    : 'Phone number must contain exactly 10 digits.'
}

export function validatePasswordLength(value, required = true) {
  if (!value && !required) return ''
  return String(value ?? '').length >= 8
    ? ''
    : 'Password must be at least 8 characters long.'
}

export function validateAuthForm(form, isSignup) {
  if (isSignup && !String(form.name ?? '').trim()) return 'Name is required.'
  if (isSignup && String(form.name).trim().length > 100) return 'Name must be 100 characters or fewer.'
  if (isSignup && !String(form.username ?? '').trim()) return 'Username is required.'
  if (isSignup && String(form.username).trim().length > 50) return 'Username must be 50 characters or fewer.'
  if (!isValidEmail(form.email)) return 'Enter a valid email address.'
  if (String(form.email).trim().length > 120) return 'Email must be 120 characters or fewer.'
  if (isSignup) {
    const phoneError = validatePhone(form.phone)
    if (phoneError) return phoneError
    return validatePasswordLength(form.password)
  }
  return String(form.password ?? '').length > 0 ? '' : 'Password is required.'
}

export function validateProfileForm(form) {
  if (!String(form.name ?? '').trim()) return 'Name is required.'
  if (String(form.name).trim().length > 100) return 'Name must be 100 characters or fewer.'
  const phoneError = validatePhone(form.phone)
  if (phoneError) return phoneError
  return validatePasswordLength(form.password, false)
}

export function validateStaffForm(form, isEditing) {
  if (!String(form.name ?? '').trim()) return 'Name is required.'
  if (String(form.name).trim().length > 100) return 'Name must be 100 characters or fewer.'
  if (!isEditing && !String(form.username ?? '').trim()) return 'Username is required.'
  if (!isEditing && String(form.username).trim().length > 50) return 'Username must be 50 characters or fewer.'
  if (!isValidEmail(form.email)) return 'Enter a valid email address.'
  if (String(form.email).trim().length > 120) return 'Email must be 120 characters or fewer.'
  const phoneError = validatePhone(form.phone)
  if (phoneError) return phoneError
  const experience = Number(form.exp)
  if (!Number.isInteger(experience) || experience < 0) return 'Experience must be a non-negative whole number.'
  return validatePasswordLength(form.password, !isEditing)
}

export function validateTrekForm(form) {
  if (!String(form.name ?? '').trim()) return 'Trek name is required.'
  if (String(form.name).trim().length > 120) return 'Trek name must be 120 characters or fewer.'
  if (!String(form.location ?? '').trim()) return 'Destination is required.'
  if (String(form.location).trim().length > 120) return 'Destination must be 120 characters or fewer.'
  if (!form.start_date || !form.end_date) return 'Start and end dates are required.'
  if (form.end_date < form.start_date) return 'End date cannot be before the start date.'
  const duration = Number(form.duration_days)
  if (!Number.isInteger(duration) || duration < 1) {
    return 'Duration must be at least one day.'
  }
  const price = Number(form.price)
  if (!Number.isFinite(price) || price < 0) return 'Price must be a non-negative number.'
  const totalSlots = Number(form.total_slots)
  const availableSlots = Number(form.available_slots)
  if (!Number.isInteger(totalSlots) || totalSlots < 1) return 'Total slots must be a positive whole number.'
  if (!Number.isInteger(availableSlots) || availableSlots < 0 || availableSlots > totalSlots) {
    return 'Available slots must be between zero and total slots.'
  }
  return ''
}
