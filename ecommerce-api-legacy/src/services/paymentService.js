function maskCard(card) {
  const text = String(card || '');
  if (text.length <= 4) return '****';
  return `${'*'.repeat(Math.max(text.length - 4, 4))}${text.slice(-4)}`;
}

class PaymentService {
  authorize(card) {
    console.log(`Processando cartão ${maskCard(card)}`);
    return String(card || '').startsWith('4') ? 'PAID' : 'DENIED';
  }
}

module.exports = PaymentService;

