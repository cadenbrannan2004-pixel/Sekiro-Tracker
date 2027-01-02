function fullOrder(saved, normal) {
  const order = [...new Set(saved)].filter((name) => normal.includes(name));
  normal.forEach((name, i) => {
    if (!order.includes(name)) order.splice(order.indexOf(normal[i - 1]) + 1, 0, name);
  });
  return order;
}

if (typeof module !== "undefined") module.exports = { fullOrder };
