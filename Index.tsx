import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ShieldCheck, Upload, User, CheckCircle, XCircle, Loader2 } from "lucide-react";
import { Button } from "@/components/button";
import { Input } from "@/components/input";
import { useToast } from "@/hooks/use-toast";

type Step = "landing" | "name" | "id" | "selfie" | "processing" | "result";

interface VerificationData {
  name: string;
  idCard: File | null;
  selfie: File | null;
}

interface VerificationResult {
  status: "Approved" | "Rejected";
}

const Index = () => {
  const [step, setStep] = useState<Step>("landing");
  const [data, setData] = useState<VerificationData>({
    name: "",
    idCard: null,
    selfie: null,
  });
  const [result, setResult] = useState<VerificationResult | null>(null);
  const { toast } = useToast();

  const handleStartVerification = () => {
    setStep("name");
  };

  const handleNameSubmit = () => {
    if (!data.name.trim()) {
      toast({
        title: "Name Required",
        description: "Please enter your full name to continue.",
        variant: "destructive",
      });
      return;
    }
    setStep("id");
  };

  const handleFileUpload = (file: File, type: "idCard" | "selfie") => {
    setData({ ...data, [type]: file });
  };

  const handleIdSubmit = () => {
    if (!data.idCard) {
      toast({
        title: "ID Required",
        description: "Please upload your government ID to continue.",
        variant: "destructive",
      });
      return;
    }
    setStep("selfie");
  };

  const handleSelfieSubmit = () => {
    if (!data.selfie) {
      toast({
        title: "Selfie Required",
        description: "Please upload a selfie for liveness check.",
        variant: "destructive",
      });
      return;
    }
    setStep("processing");
    submitVerification();
  };

  const submitVerification = async () => {
    try {
      const formData = new FormData();
      formData.append("name", data.name);
      if (data.idCard) formData.append("id_card", data.idCard);
      if (data.selfie) formData.append("selfie", data.selfie);

      const response = await fetch("http://localhost:5000/api/verify", {
        method: "POST",
        body: formData,
      });

      const resultData: VerificationResult = await response.json();
      setResult(resultData);
      setStep("result");
    } catch (error) {
      toast({
        title: "Verification Failed",
        description: "Unable to connect to verification service. Please try again.",
        variant: "destructive",
      });
      setStep("selfie");
    }
  };

  const handleReset = () => {
    setStep("landing");
    setData({ name: "", idCard: null, selfie: null });
    setResult(null);
  };

  return (
    <div className="min-h-screen bg-background flex items-center justify-center p-4">
      <AnimatePresence mode="wait">
        {step === "landing" && (
          <motion.div
            key="landing"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            transition={{ duration: 0.5 }}
            className="text-center max-w-md"
          >
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.2, type: "spring", stiffness: 200 }}
            >
              <ShieldCheck className="w-24 h-24 mx-auto mb-6 text-primary glow-primary" />
            </motion.div>
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.3 }}
              className="text-5xl font-bold mb-4 text-foreground"
            >
              VeriEasy Identity Secure
            </motion.h1>
            <motion.p
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.4 }}
              className="text-xl text-muted-foreground mb-8"
            >
              AI-Powered Verification in Seconds
            </motion.p>
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.5 }}
            >
              <Button
                onClick={handleStartVerification}
                size="lg"
                className="rounded-full px-8 py-6 text-lg font-semibold glow-primary glow-primary-hover transition-all duration-300"
              >
                Start Verification
              </Button>
            </motion.div>
          </motion.div>
        )}

        {step === "name" && (
          <motion.div
            key="name"
            initial={{ opacity: 0, x: 100 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -100 }}
            transition={{ duration: 0.3 }}
            className="w-full max-w-md"
          >
            <div className="bg-card border border-border rounded-2xl p-8 shadow-2xl">
              <div className="flex items-center gap-3 mb-6">
                <User className="w-6 h-6 text-primary" />
                <h2 className="text-2xl font-semibold text-foreground">Step 1 of 3</h2>
              </div>
              <p className="text-muted-foreground mb-6">Please enter your full name</p>
              <Input
                type="text"
                placeholder="Full Name"
                value={data.name}
                onChange={(e) => setData({ ...data, name: e.target.value })}
                className="mb-6 h-12 text-lg bg-input border-border"
              />
              <Button
                onClick={handleNameSubmit}
                className="w-full h-12 text-lg font-semibold"
                size="lg"
              >
                Next
              </Button>
            </div>
          </motion.div>
        )}

        {step === "id" && (
          <motion.div
            key="id"
            initial={{ opacity: 0, x: 100 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -100 }}
            transition={{ duration: 0.3 }}
            className="w-full max-w-md"
          >
            <div className="bg-card border border-border rounded-2xl p-8 shadow-2xl">
              <div className="flex items-center gap-3 mb-6">
                <Upload className="w-6 h-6 text-primary" />
                <h2 className="text-2xl font-semibold text-foreground">Step 2 of 3</h2>
              </div>
              <p className="text-muted-foreground mb-6">Upload a photo of your Government ID</p>
              <label
                htmlFor="id-upload"
                className="block border-2 border-dashed border-border rounded-xl p-8 text-center cursor-pointer hover:border-primary transition-colors duration-300 mb-6"
              >
                <Upload className="w-12 h-12 mx-auto mb-3 text-muted-foreground" />
                <p className="text-foreground font-medium mb-1">
                  {data.idCard ? data.idCard.name : "Click to upload ID"}
                </p>
                <p className="text-sm text-muted-foreground">PNG, JPG up to 10MB</p>
                <input
                  id="id-upload"
                  type="file"
                  accept="image/*"
                  onChange={(e) => e.target.files && handleFileUpload(e.target.files[0], "idCard")}
                  className="hidden"
                />
              </label>
              <Button
                onClick={handleIdSubmit}
                className="w-full h-12 text-lg font-semibold"
                size="lg"
              >
                Next
              </Button>
            </div>
          </motion.div>
        )}

        {step === "selfie" && (
          <motion.div
            key="selfie"
            initial={{ opacity: 0, x: 100 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -100 }}
            transition={{ duration: 0.3 }}
            className="w-full max-w-md"
          >
            <div className="bg-card border border-border rounded-2xl p-8 shadow-2xl">
              <div className="flex items-center gap-3 mb-6">
                <User className="w-6 h-6 text-primary" />
                <h2 className="text-2xl font-semibold text-foreground">Step 3 of 3</h2>
              </div>
              <p className="text-muted-foreground mb-6">Upload a selfie for liveness check</p>
              <label
                htmlFor="selfie-upload"
                className="block border-2 border-dashed border-border rounded-xl p-8 text-center cursor-pointer hover:border-primary transition-colors duration-300 mb-6"
              >
                <Upload className="w-12 h-12 mx-auto mb-3 text-muted-foreground" />
                <p className="text-foreground font-medium mb-1">
                  {data.selfie ? data.selfie.name : "Click to upload selfie"}
                </p>
                <p className="text-sm text-muted-foreground">PNG, JPG up to 10MB</p>
                <input
                  id="selfie-upload"
                  type="file"
                  accept="image/*"
                  onChange={(e) => e.target.files && handleFileUpload(e.target.files[0], "selfie")}
                  className="hidden"
                />
              </label>
              <Button
                onClick={handleSelfieSubmit}
                className="w-full h-12 text-lg font-semibold"
                size="lg"
              >
                Submit Verification
              </Button>
            </div>
          </motion.div>
        )}

        {step === "processing" && (
          <motion.div
            key="processing"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="text-center"
          >
            <motion.div
              animate={{ rotate: 360 }}
              transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
            >
              <Loader2 className="w-16 h-16 mx-auto mb-4 text-primary" />
            </motion.div>
            <h2 className="text-2xl font-semibold text-foreground mb-2">Processing...</h2>
            <p className="text-muted-foreground">Verifying your identity</p>
          </motion.div>
        )}

        {step === "result" && result && (
          <motion.div
            key="result"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            exit={{ opacity: 0, scale: 0.9 }}
            transition={{ duration: 0.5 }}
            className="text-center max-w-md"
          >
            <motion.div
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.2, type: "spring", stiffness: 200 }}
            >
              {result.status === "Approved" ? (
                <CheckCircle className="w-24 h-24 mx-auto mb-6 text-green-500 glow-primary" />
              ) : (
                <XCircle className="w-24 h-24 mx-auto mb-6 text-destructive" />
              )}
            </motion.div>
            <h2 className="text-4xl font-bold mb-4 text-foreground">
              {result.status === "Approved" ? "Verification Approved" : "Verification Rejected"}
            </h2>
            <p className="text-xl text-muted-foreground mb-8">
              {result.status === "Approved"
                ? "Your identity has been successfully verified."
                : "We were unable to verify your identity. Please try again."}
            </p>
            <Button
              onClick={handleReset}
              size="lg"
              className="rounded-full px-8 py-6 text-lg font-semibold"
            >
              Start New Verification
            </Button>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};

export default Index;
