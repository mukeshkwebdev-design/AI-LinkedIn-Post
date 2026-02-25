$(document).ready(function() {

    // Initialize Bootstrap Toast
    const copyToast = new bootstrap.Toast(document.getElementById('copyToast'));

    $("#postForm").on("submit", function(e) {
        e.preventDefault(); 

        let payload = {
            topic: $("#topic").val(),
            target_audience: $("#target_audience").val(),
            tone: $("#tone").val(),
            framework: $("#framework").val(),
            length: $("#length").val()
        };

        // UI updates: Loading state
        $("#btnText").text("Writing your post...");
        $("#btnSpinner").removeClass("d-none");
        $("#generateBtn").prop("disabled", true).removeClass("btn-primary").addClass("btn-secondary");
        $("#resultCard").addClass("d-none");
        $("#generatedPost").val("");

        $.ajax({
            url: "/generate_post",
            type: "POST",
            contentType: "application/json",
            data: JSON.stringify(payload),
            success: function(response) {
                if (response.success) {
                    $("#resultCard").removeClass("d-none");

                    // Typewriter Effect
                    let text = response.post;
                    let i = 0;
                    $("#generatedPost").val("");

                    function typeWriter() {
                        if (i < text.length) {
                            $("#generatedPost").val($("#generatedPost").val() + text.charAt(i));
                            // Auto-scroll to bottom of textarea while typing
                            let textarea = document.getElementById("generatedPost");
                            textarea.scrollTop = textarea.scrollHeight;
                            i++;
                            setTimeout(typeWriter, 10); // Adjust typing speed here (10ms)
                        }
                    }
                    typeWriter();

                } else {
                    alert("Error generating post.");
                }
            },
            error: function(xhr) {
                alert("An error occurred: " + xhr.responseText);
            },
            complete: function() {
                // Reset button
                $("#btnText").text("Generate Magic");
                $("#btnSpinner").addClass("d-none");
                $("#generateBtn").prop("disabled", false).addClass("btn-primary").removeClass("btn-secondary");
            }
        });
    });

    // Copy to clipboard with Toast Notification
    $("#copyBtn").on("click", function() {
        let textarea = document.getElementById("generatedPost");
        textarea.select();
        textarea.setSelectionRange(0, 99999); // For mobile devices

        navigator.clipboard.writeText(textarea.value).then(() => {
            copyToast.show();
        }).catch(err => {
            // Fallback for older browsers
            document.execCommand("copy");
            copyToast.show();
        });
    });
});