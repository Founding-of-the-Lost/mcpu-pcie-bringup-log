(* blackbox *) module native #(parameter P=0)(input a,output q);endmodule
module top(input a,output q);native #(.P(3)) u(a,q);endmodule
