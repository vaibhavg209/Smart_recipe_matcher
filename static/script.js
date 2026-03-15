$(document).ready(function() {
    // Recipe matching
    $('#ingredients-form').on('submit', function(e) {
        e.preventDefault();
        const ingredients = $('#ingredients').val();

        $.post('/get_recipes', { ingredients: ingredients }, function(data) {
            $('#matched-recipes').empty();
            $('#missing-ingredients').empty();

            $.each(data.matched_recipes, function(recipe, match_count) {
                $('#matched-recipes').append('<li>' + recipe + ' (Matches: ' + match_count + ')</li>');
            });

            $.each(data.missing_ingredients, function(recipe, missing) {
                $('#missing-ingredients').append('<li>' + recipe + ' (Missing: ' + missing.join(', ') + ')</li>');
            });
        });
    });

    // Purchase ingredients
    $('#purchase-btn').on('click', function() {
        const missingIngredients = $('#missing-ingredients li').map(function() { return $(this).text(); }).get().join(',');

        $.post('/purchase_ingredients', { missing_ingredients: missingIngredients }, function(data) {
            $('#purchase-links').empty();
            $.each(data.purchase_links, function(ingredient, link) {
                $('#purchase-links').append('<li><a href="' + link + '" target="_blank">Buy ' + ingredient + '</a></li>');
            });
        });
    });

    // Chatbot
    $('#chat-submit').on('click', function() {
        const userMessage = $('#chat-input').val();
        
        $.post('/chatbot', { message: userMessage }, function(data) {
            $('#chatbox').append('<p>User: ' + userMessage + '</p>');
            $('#chatbox').append('<p>Bot: ' + data.response + '</p>');
            $('#chat-input').val('');
        });
    });
});
