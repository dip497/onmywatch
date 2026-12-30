export const title = "Shipping a Paid Order";

const ORDER = { cart: "In the cart", paid: "Paid", shipped: "Shipped" };
const JOB = { none: "No job yet", waiting: "Waiting for a worker", running: "Being packed", done: "Packed" };
export const state = ({ order, job }) => ({ Order: ORDER[order], "Packing job": JOB[job] });

const WORDS = {
  YouPay: "you pay",
  AWorkerPicksItUp: "a worker picks it up",
  TheWorkerCrashes: "the worker crashes",
  TheParcelShips: "the parcel ships",
  Finished: "nothing more happens",
};
export const step = (action) => WORDS[action];

export const rules = {
  NoShippingBeforePayment: "Nothing is packed before you pay",
  PaidOrderShips: "Every paid order ships in the end",
};
