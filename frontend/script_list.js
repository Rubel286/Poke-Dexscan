fetch('/api/pokemon')
    .then(response => response.json())
    .then(data => {
        const grid = document.getElementById('pokemon-grid');
        const modal = document.getElementById('modal');
        const modalContent = document.getElementById('modal-content-details');
        const closeModal = document.querySelector('.close-modal');

        Object.keys(data).forEach(name => {
            const pokemon = data[name];
            const card = document.createElement('div');
            card.className = 'pokemon-card';
            card.innerHTML = `
                <img src="${pokemon.image_url}" alt="${name}">
                <h3>${name}</h3>
                <p>Type: ${pokemon.type.join(' & ')}</p>
            `;
            card.onclick = () => {
                modalContent.innerHTML = `
                    <h2>${name}</h2>
                    <div class="pokedex-entry">
                        <img src="${pokemon.image_url}" alt="${name}">
                        <div>
                            <h3>Description</h3>
                            <p>${pokemon.description}</p>
                            <h3>Type</h3>
                            <p>${pokemon.type.join(' & ')}</p>
                            <h3>Location</h3>
                            <p>${pokemon.location}</p>
                            <h3>Evolutions</h3>
                            <p>${pokemon.evolutions.join(' → ')}</p>
                        </div>
                    </div>
                `;
                modal.style.display = 'flex';
            };
            grid.appendChild(card);
        });

        closeModal.onclick = () => {
            modal.style.display = 'none';
        };

        window.onclick = (event) => {
            if (event.target == modal) {
                modal.style.display = 'none';
            }
        };
    })
    .catch(error => {
        document.getElementById('pokemon-grid').innerHTML = `<p style="color: red;">Error loading Pokémon: ${error}</p>`;
    });