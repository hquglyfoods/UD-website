// Shared by the build and the live CMS renderer. Keep unfamiliar names intact.
function menuDescription(value) {
  const brands = ['Hot Cheetos', 'Blue Takis', 'Lotus Biscoff', 'Cheetos', 'Nutella',
    'Korean', 'Oreo', 'Biscoff', 'Ovomaltine', 'Buldak', 'Lotus', 'Takis'];
  const copy = String(value || '').trim()
    .replace(/\b(our|a|an|crispy|crunchy|delicious|real|rich|smooth|creamy|refreshing|premium|fruit|syrup|blend|lemonade|tea|smoothie|mango|sugar|cookie|cookies|topping|toppings|crushed|blended|coated|layered|paired|served|for|on|from|your|favorite|ice|cream|donuts?|corn|dogs?|panko|cheese|sauce|topped|with|filled|fresh|potato|original|handmade|chocolate|strawberry|milk|banana|and|the|of|made|in|house|bites|slices|drizzle|covered|sweet|spicy|choice|filling|vanilla|crumb|bread|coating|matcha|glaze[ds]?|almonds?|crunch|mozzarella|pistachios?|hazelnuts?|caramel|cinnamon|custard|sprinkles?|powdered|whipped|roasted|toasted|dipped|stuffed|batter|coconut|peanuts?|butter|berries|blueberry|raspberry|peach|yogurt|honey|sliced|melted|flavored|flavor|hot|cold)\b/gi, word => word.toLowerCase())
    .replace(new RegExp('\\b(' + brands.join('|') + ')\\b', 'gi'),
      word => brands.find(name => name.toLowerCase() === word.toLowerCase()))
    .replace(/\b(?:hand-rolled|in-house|made-to-order)\b/gi, word => word.replace(/-/g, '‑'));
  return copy.replace(/(^|[.!?]\s+)[a-z]/g, start => start.toUpperCase());
}
if (typeof module !== 'undefined') module.exports = menuDescription;
